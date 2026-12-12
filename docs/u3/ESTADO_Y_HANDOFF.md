# ESTADO Y HANDOFF — ALERTA SEDE U3 (leer primero tras compactar)

> Resumen de continuidad al **12-dic-2026**. Si algo contradice la conversación,
> este documento + el repo mandan. Repo: `github.com/alexispferrada-wq/alerta-sede`
> (todo se commitea y pushea en el acto — también se evalúa).

## Cómo trabajar con Alexis (ADHD) — OBLIGATORIO
- Respuestas **cortas**. **Una sola instrucción/paso por vez.**
- Nunca bombardear con planes largos. Explicar con ejemplos simples.
- Registrar **todo en GitHub + Kanban** (Project #3), aunque se cierre el mismo día.
- Alumno único: Alexis Ferrada Pérez, G08. Docente: Manuel Esteban Rojas Villarroel.

## Fechas y notas (medición)
- Eval 3 (informe U3): **martes 15-dic-2026, 23:55** (objetivo interno: subir 21:00).
- Eval 4 (Comunicación/defensa): **jueves 17-dic-2026, 21:50** (según sistema; el alumno mencionó 21, confirmar).
- Notas: U1 **5,4** (78,70 pts rúbrica) · U2 **6,4** (91,55 pts). Asistencia 67% (36/54 h), mínimo 60%.
- Proyección: pasar es probable; el informe 15-dic es la llave.

## Decisiones cerradas del proyecto
- Producto usuario: **Android Studio (Kotlin)** por instrucción del docente (si el informe dice Android, se hace Android). React `app/` = laboratorio, no entregable.
- Servidor: **VPS `trackvps`** (148.113.179.225, SSH alias `trackvps`), Docker aislado de TrackAI, dominio objetivo **`alertasede.tusitioya.cl`** (DNS aún no creado), B-plan pendrive `dist/`.
- Datos: PostgreSQL + JSONB. Pruebas automatizadas desde 0. Solo honesto. Informe primero con núcleo real mínimo.

## Pilares (orden de trabajo: 1 por vez, análisis → simulador HTML lab → implementar en motor)

| Pilar | Regla (resumen) | Análisis | Simulador | Motor VPS | Kanban |
|---|---|---|---|---|---|
| 1 Lluvia | **2 relojes**: ahora (intensidad) + hoy (acum. 24 h). Amarilla >5 mm/h o ≥20 mm; Roja ≥12 mm/h o ≥40 mm; Sin datos >30 min | `PILAR1_LLUVIA_ANALISIS.md` | `lab/simulador_pilar1_lluvia.html` | ✅ `evaluaciones_pilar1` | #25 **Terminado** |
| 2 Protestas | Señal corroborada: 1 señal=Amarilla; noticia+fotos (≥3 agrupados) u Ops confirma=Roja; expira 3 h; Sin datos >60 min | `PILAR2_PROTESTAS_ANALISIS.md` | `lab/simulador_pilar2_protestas.html` | ✅ `evaluaciones_pilar2` (reportes=0 aún) | #26 **Terminado** |
| 3 Accidentes | Igual P2 pero evento accidente en ejes críticos; 2 medios distintos = Roja; congestión >45 min (U1) | `PILAR3_ACCIDENTES_ANALISIS.md` | `lab/simulador_pilar3_accidentes.html` | ✅ `evaluaciones_pilar3` (reportes=0 aún) | #28 **Terminado** |
| 4 Noticias oficiales | **Autoridad**: SENAPRED Amarilla→Amarilla, Roja→Roja directa; GDACS Chile relevante→Amarilla; corte Enel/SMAPA confirmado→Amarilla; Sin datos >120 min; rige hasta que la autoridad levanta | `PILAR4_NOTICIAS_ANALISIS.md` | `lab/simulador_pilar4_noticias.html` | ✅ `evaluaciones_pilar4` + `alertas_oficiales` (191 GDACS, 0 Chile; SENAPRED heartbeat/manual) | #29 **Terminado** |
| 5 Reportes alumnos | ≥3 alumnos distintos agrupados (≤3 h, foto) = Amarilla; ≥1 verificado comunidad (CU-06, ≥5 votos) = Roja; **distancia GPS + rostros/patentes difuminados por IA obligatorios** (Ley 21.719); **foto verificada por IA antes de publicar** (real, ahora, ahí) vía Cloudflare Workers AI — diseño en `PILAR5_IA_VERIFICACION.md` | `PILAR5_REPORTES_ANALISIS.md` | `lab/simulador_pilar5_reportes.html` | ✅ `evaluaciones_pilar5` + `reportes_colaborativos` con columnas IA (vacía hasta la app/Worker; alimenta P2/P3) | #30 **Terminado** |

## Infraestructura viva (VPS)
- Contenedores: `alerta-pg` (Postgres 16, healthy, sin puerto público), `alerta-capturador` (clima cada 5 min + evalúa P1/P2/P3/P4), `alerta-noticias` (Google News RSS cada 15 min, Pilares 2–3), `alerta-oficiales` (GDACS/SENAPRED cada 60 min, Pilar 4).
- Tablas: `capturas` (clima), `noticias` (222 P2 + 266 ciclo P3 = 488 al implementar P3), `evaluaciones_pilar1/2/3/4/5`, `alertas_oficiales` (191 GDACS primera corrida), `reportes_colaborativos` (vacía hasta la app).
- Clave DB solo en VPS `~/alerta-sede/infra/vps/.env` (600). Nunca en Git/chat.
- Captura local del Mac: pausada (VPS es única fuente).
- Docs clave: `docs/u3/DOCUMENTACION_DESPLIEGUE_VPS.md`, `INVENTARIO_MICROSERVICIOS.md`, `CONTEXTO_SELLADO_TIHV43.md` (en raíz del repo).

## Microservicios (foto 12-dic)
- MS-02 Ingesta: 🟢 los 5 pilares en motor (P5 cuenta 0 hasta la app/API).
- MS-01 Auth, MS-03 Doble Botón, MS-04 Push, MS-05 Reportes: 🟡 solo referencia JS probada (tests 18/18), sin despliegue. Deuda: claves demo en `secureCoding.mjs` a sacar al implementar API.

## Word (informe) — estado
- Archivo: `docs/u3/INFORME_FINAL_SUMATIVA_03_Alerta_Sede.docx` (plantilla oficial).
- Lleno: **I Equipo Líder, II Objetivos** completos; **§5.1.1** con reglas Pilar 1 y Pilar 2.
- Script reproducible: `docs/u3/_fill_informe.py` (idempotente; tiene guard para no duplicar Pilar 2).
- Pendiente: III, IV, resto de V, VI, VII, VIII, portada (cajas de texto: editar XML), referencias (reusar U1), listas.

## Siguiente paso único al retomar
**Informe Word**: insertar reglas Pilar 3, 4 y 5 en §5.1.1 (P1/P2 ya están) y seguir con la Sección III desde U1/U2. Después: app Android (MS-01/03/04/05) y dominio `alertasede.tusitioya.cl`.
