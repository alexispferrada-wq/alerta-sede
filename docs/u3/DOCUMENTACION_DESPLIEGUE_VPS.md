# DOCUMENTACIÓN DE DESPLIEGUE EN VPS — ALERTA SEDE (TIHV43 · Unidad 3)

> Registro técnico del montaje del sistema de captura multi-riesgo en el VPS,
> para trasladar al informe final (secciones 5.2 Arquitectura y Gestión de Base
> de Datos, 5.4 Despliegue y QA). Fecha de montaje: **12 de diciembre de 2026**.

---

## 1. Servidor y contexto (inventario verificado)

| Ítem | Valor |
|---|---|
| Alias SSH | `trackvps` (`~/.ssh/config`) |
| Host / IP | `serversiti.work` / `148.113.179.225` |
| Usuario | `ubuntu` (llave `id_ed25519_trackai_vps`) |
| Rol actual del equipo | Edge Gateway de TrackAI: Caddy (80/443), landings, correo, descargas |
| Recursos (12-dic-2026) | RAM 7,6 GiB (5,9 GiB disponibles) · Disco 72 GB, 15 GB libres (80% usado) |
| Docker | Compose v5.8.1, contenedores TrackAI en producción (no se tocaron) |

**Regla de convivencia:** Alerta Sede comparte **hardware**, no servicios. Todo lo
de este proyecto vive en contenedores, red, volumen y credenciales propios.

## 2. Arquitectura desplegada

```text
Open-Meteo API (sin clave, coordenadas INACAP Sede Maipú -33.5098, -70.7574)
        │
        ▼  cada 5 minutos
┌────────────────────────────── VPS trackvps ──────────────────────────────┐
│  alerta-capturador (Python 3.12 + psycopg)                               │
│        │  inserta con ON CONFLICT DO NOTHING (clave: ts)                │
│        ▼                                                                │
│  alerta-pg (PostgreSQL 16-alpine)  ── solo red interna alerta-net ──    │
│    tabla capturas (relacional) + raw_json JSONB (payload crudo API)     │
└─────────────────────────────────────────────────────────────────────────┘
        ▲
        │  (pendiente: app Android / API pública — ver §8)
   alertasede.tusitioya.cl (DNS aún no creado)
```

| Servicio | Contenedor | Imagen / build | Puertos publicados |
|---|---|---|---|
| Base de datos | `alerta-pg` | `postgres:16-alpine` | **Ninguno** (solo `5432/tcp` interno) |
| Capturador | `alerta-capturador` | `./capturador` (Python 3.12-alpine + psycopg) | Ninguno |
| Noticias (Pilar 2) | `alerta-noticias` | Misma imagen, `capturar_noticias.py` (Google News RSS cada 15 min) | Ninguno |

Archivos versionados en el repo: `infra/vps/docker-compose.yml`,
`infra/vps/capturador/Dockerfile`, `infra/vps/capturador/capturar_clima_pg.py`,
`infra/vps/.env.example`. El `.env` real existe **solo en el VPS**
(`~/alerta-sede/infra/vps/.env`, permisos 600, clave generada en el server).

## 3. Modelo de datos (tabla `capturas`)

| Columna | Tipo | Uso |
|---|---|---|
| `ts` | TEXT PK | Hora de la muestra (API, America/Santiago) |
| `temp_c`, `hum_pct`, `prec_mm`, `lluvia_mm`, `viento_kmh`, `rafagas_kmh` | DOUBLE PRECISION | Datos tipados para consultas y semáforo |
| `raw_json` | JSONB | Payload crudo completo de la API (trazabilidad) |
| `source` | TEXT | `open-meteo-current` · `sqlite-mac-previa` · `archive-hourly-backfill` |
| `captured_at` | TIMESTAMPTZ | Momento de inserción (default `now()`) |

Índice B-Tree: `idx_capturas_ts`.

## 4. Qué se montó y cómo (pasos ejecutados)

1. Inventario de solo lectura del VPS (recursos, Docker, puertos 80/443 de TrackAI).
2. Creación de archivos Compose + capturador en el repo (`infra/vps/`).
3. Copia por SCP a `~/alerta-sede/infra/vps/` en el VPS.
4. Generación del `.env` **en el server** (clave aleatoria de 48 caracteres hex, `chmod 600`).
5. `docker compose up -d --build` → red `alerta-net`, volumen `alerta-pgdata`,
   contenedores `alerta-pg` (healthy) y `alerta-capturador`.
6. Migración de la serie local (SQLite en el Mac, 49 muestras) a PostgreSQL.
7. Relleno del hueco nocturno 00:45–12:45 (12-dic) desde Open-Meteo Archive horario.
8. Pausa de la captura local del Mac: el VPS queda como **única fuente 24/7**.

## 5. Verificación (evidencia, 12-dic-2026 ~12:57)

```text
alerta-capturador | OK captura 2026-12-12T12:45 | temp=19.4C | prec=0.08mm | total filas=1
```

| Consulta | Resultado |
|---|---|
| Total de muestras en VPS | **61** (11-dic 12:30 → 12-dic 12:45) |
| Por fuente | `sqlite-mac-previa` 48 · `archive-hourly-backfill` 12 · `open-meteo-current` 1 |
| Temperatura | mín 14,2 °C · máx 23,7 °C · prom. 19,4 °C |
| Humedad promedio | 73,7 % |
| Precipitación máx. por intervalo | 1,08 mm (no supera el umbral de disparo de 5,0 mm/h del OE2) |
| Ráfaga máxima | 41 km/h |

> Nota de consistencia: la muestra `2026-12-12T12:45` existía en ambas fuentes;
> prevaleció la fila del VPS (`open-meteo-current`). El hueco sub-horario
> `00:30` del 12-dic queda sin muestra de 15 min (cubierto a nivel horario).

## 6. Operación (comandos)

```bash
ssh trackvps                          # entrar al VPS
cd ~/alerta-sede/infra/vps            # carpeta del proyecto Alerta Sede
docker compose ps                     # estado de contenedores
docker compose logs -f capturador     # ver capturas en vivo (cada 5 min)
docker compose restart capturador     # reiniciar capturador
docker compose down                   # detener (CONSERVA datos en el volumen)
docker compose down -v                # ⚠ BORRA los datos — no usar en producción

# Consulta rápida a la base:
docker compose exec db psql -U alerta -d alerta_sede \
  -c "SELECT count(*), min(ts), max(ts) FROM capturas;"

# Respaldo manual de la base:
docker compose exec -T db pg_dump -U alerta -d alerta_sede > respaldo_$(date +%F).sql
```

Captura local anterior (Mac): automatización pausada tras 129 corridas;
script conservado en `docs/u3/evidencias/capturar_clima.py`.

**Motor del semáforo Pilar 1 (MS-02, implementado 12-dic-2026):** en cada ciclo,
el capturador evalúa el Modelo «2 relojes» (intensidad ahora ×4 desde mm/15 min +
acumulado 24 h desde `capturas`) y guarda el resultado en `evaluaciones_pilar1`.
Primera evaluación real: muestra `2026-12-12T13:30`, intensidad 0,12 mm/h,
acumulado 14,41 mm → **VERDE**. Consulta del último nivel:

```bash
docker compose exec db psql -U alerta -d alerta_sede \
  -c "SELECT sample_ts,nivel,intensidad_mm_h,acum24_mm,motivo FROM evaluaciones_pilar1 ORDER BY id DESC LIMIT 1;"
```

## 7. Seguridad y aislamiento

- Red Docker propia (`alerta-net`); sin compartir la red de TrackAI.
- PostgreSQL **sin puerto publicado**: no accesible desde internet.
- Credenciales solo en el `.env` del VPS (600); `.env.example` con placeholder en Git.
- Rotación de logs acotada (10 MB × 3 archivos por contenedor) — disco al 80%.
- No se modificaron el Caddy ni ningún contenedor de TrackAI.

## 8. Limitaciones y pasos siguientes (para el informe)

1. **Dominio aún no conectado:** `alertasede.tusitioya.cl` requiere crear el
   registro en Cloudflare (zona ya de la cuenta) y exponer la app/API vía
   Caddy existente o Cloudflare Tunnel — decisión de despliegue final.
2. **App Android (indicación del docente):** pendiente de construir en
   Android Studio (Kotlin); consumirá esta misma base/API.
3. **Respaldo:** implementar `pg_dump` periódico (bitácora en Anexo A).
4. **Granularidad:** la API actual entrega cada ~15 min; el capturador corre
   cada 5 min y deduplica por `ts`. El relleno histórico es horario y está
   declarado con `source='archive-hourly-backfill'`.

## 9. Mapeo a criterios de rúbrica U3

| Criterio | Evidencia en este despliegue |
|---|---|
| 3.1.2.3 Estructura de BD | Tabla relacional 3FN + JSONB, PK e índice B-Tree |
| 3.1.2.4 Optimización/normalización | Deduplicación por PK, consultas por índice de tiempo |
| 3.1.3.5 Seguridad | Secretos por entorno, sin puertos públicos, red aislada |
| 3.1.4.7 Entorno de trabajo | Docker Compose en VPS, reproducible |
| 3.1.4.8 Documentación | Este documento + archivos versionados en `infra/vps/` |
| 3.1.5.x Pruebas | Serie real de capturas como evidencia de ingesta (5 min, 24/7) |
| 3.1.1.x / RF03 Semáforo | Motor Pilar 1 en el capturador + historial `evaluaciones_pilar1` + simulador de laboratorio |

## 10. Capturador de noticias y Pilar 2 (implementado 12-dic-2026)

- Servicio `alerta-noticias`: cada 15 min consulta Google News RSS (protesta Maipú, manifestación Maipú, corte Av. Pajaritos, Metro Santiago Bueras cierre) y persiste en `noticias` (título, enlace único, fecha, consulta, `match_lugar`/`match_evento`, `raw_json` JSONB).
- Primera corrida verificada: **222 noticias** insertadas, 104 con lugar+evento, **0 recientes (≤2 h)** — coherente con el análisis: RSS es señal tardía/ruidosa.
- El capturador de clima ahora también evalúa el Pilar 2 en cada ciclo y guarda en `evaluaciones_pilar2`. Primera evaluación con fuente fresca: **VERDE** (0 recientes, reportes=0, confirmación Ops=false). La rama Roja por noticia+fotos queda cableada en la función pura, pero **inactiva** hasta conectar reportes de alumnos (Pilar 5/app).

## 11. Pilar 3 Accidentes (implementado 12-dic-2026)

- El servicio `alerta-noticias` sumó 4 consultas de accidentes (Vespucio Sur, choque Pajaritos, colisión Camino a Melipilla, accidente Maipú tránsito) y palabras de evento (accidente, choque, colisión, pista cortada). Primera corrida: **266 noticias nuevas** (total tabla: **488**).
- El capturador de clima evalúa además el Pilar 3 (`evaluaciones_pilar3`): cuenta noticias recientes (≤2 h) de consultas de accidente con lugar+evento y medios distintos (`fuente`). Primera evaluación con fuente fresca: **VERDE** (0 recientes; el caso real Pajaritos/Las Parcelas del 11-dic ya expiró de la ventana).
- Rama Roja por “noticia + reportes agrupados” cableada en la función pura (probada con 7 casos), inactiva en reportes=0 hasta conectar la app (Pilar 5). La separación Pilar 2/Pilar 3 se hace por el valor de la columna `consulta`, evitando doble conteo del mismo titular.

## 12. Pilar 4 Alertas Oficiales (implementado 12-dic-2026)

- Nuevo servicio `alerta-oficiales` (`capturar_oficiales.py`, cada 60 min): descarga el RSS de **GDACS** (sin clave) y upserta cada evento en `alertas_oficiales` (fuente, `nivel_origen`, país/iso3, tipo, fechas, `raw_json` JSONB). Marca `relevante_vigente` solo si Chile + Orange/Red + vigente; el resto queda como evidencia sin gatillar. Primera corrida: **191 eventos** (187 Green, 4 Orange, **0 relevantes en Chile**), más heartbeat `GDACS_PING`.
- **SENAPRED (timebox):** intento de extracción de Alerta Roja/Amarilla con mención a Maipú/RM. El sitio responde la home (sin texto de alertas): el ciclo guarda heartbeat `sin_extraccion` como auditoría. El camino operativo es el ingreso manual validado `fuente='SENAPRED_MANUAL'` en la misma tabla (manda la fila SENAPRED más reciente; una fila `NINGUNA` la levanta).
- El capturador de clima evalúa además el Pilar 4 (`evaluaciones_pilar4`): SENAPRED Roja→ROJA directa, Amarilla/GDACS relevante/corte confirmado→AMARILLA, fuente >120 min→SIN_DATOS. Primera evaluación con fuente fresca: **VERDE**. Función pura probada en contenedor con 7 casos. `corte_confirmado` (Enel/SMAPA) queda en `false` hasta la confirmación manual de Operaciones.

## 13. Pilar 5 Reportes de Alumnos (implementado 12-dic-2026)

- Tabla `reportes_colaborativos` en el VPS (categorías U2, GPS, votos, estados CU-06) con dos reglas del alumno: `distancia_sede_m` calculada desde el GPS de la foto, y `imagen_anonimizada` obligatoria para contar — **rostros y patentes difuminados por IA antes de publicar** (Ley 21.719 de Protección de Datos Personales: el rostro es dato biométrico sensible), además de EXIF depurado.
- El motor evalúa el Pilar 5 (`evaluaciones_pilar5`): ≥1 verificado por la comunidad (≥5 votos netos, ≤3 h) → ROJA; ≥3 alumnos distintos agrupados → AMARILLA; si no, VERDE. Solo suma un reporte válido (foto anonimizada + EXIF depurado + GPS + no descartado), agrupado por categoría + zona crítica.
- El mismo conteo de agrupados alimenta a Pilares 2 y 3 (reemplaza el `0` fijo). Sin app/API aún, la tabla nace vacía y los conteos son 0 — limitación declarada; la creación real de reportes llega con MS-05/app Android.

## 14. API del semáforo (implementada 12-dic-2026)

- Nuevo servicio `alerta-api` (`infra/vps/api/api_semaforo.py`, solo biblioteca estándar + psycopg): `GET /health` y `GET /api/semaforo` devuelven el nivel global y la última evaluación de los cinco pilares con sus motivos, leyendo las tablas `evaluaciones_pilar1..5`. Escrituras respondidas con 405; rutas desconocidas, 404.
- Publicado **solo en `127.0.0.1:8091`** del host (la base sigue sin puerto público); la exposición externa llegará con el dominio mediante proxy inverso + autenticación. Detalle completo en `docs/u3/API_SEMAFORO.md`.
- Verificación en vivo: `/health` OK; `/api/semaforo` con los 5 pilares (al momento de la prueba: **Pilar 1 en AMARILLA** por acumulado real de 24 h, resto VERDE → global AMARILLA).

## 15. Dominio público vía Cloudflare Tunnel (implementado 13-dic-2026)

- Túnel `alerta-sede` (Cloudflare Tunnel, sin abrir puertos en el VPS): `alertasede.tusitioya.cl` → `http://127.0.0.1:8091` (la API sigue escuchando solo en localhost; las escrituras exigen token de login, la lectura del semáforo es pública para la demo).
- Respaldo en el VPS: `~/.cloudflared/` (certificado y credenciales del túnel — **nunca versionados**), `config.yml` con el ingress sobre, y servicio systemd `alerta-tunel.service` (reinicio automático).
- Verificación: `curl https://alertasede.tusitioya.cl/health` → `{"ok": true}` y `/api/semaforo` responde el nivel global desde internet.
- La app Android en el emulador sigue usando el túnel SSH + `adb reverse` en desarrollo; con el dominio ya creado, el paso siguiente de la app es apuntar a `https://alertasede.tusitioya.cl` (también sirve para teléfono físico).
