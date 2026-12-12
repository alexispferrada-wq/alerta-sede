# PILAR 5 — REPORTES DE ALUMNOS EN TERRENO (Análisis y decisión)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Estado: **DECIDIDA** — regla de §4 aprobada por el alumno el 12-dic-2026, con dos exigencias suyas incorporadas en §3: **capturar la distancia** GPS del reporte y **difuminar rostros y patentes con IA** antes de publicar (privacidad, Ley 21.719).
> Todo el trabajo del proyecto se versiona en este repositorio (evaluación 3.1.3.6 / 3.1.4.8).

## Resumen para defender (memoriza esto)

> **El Pilar 5 es el ojo en terreno: un alumno solo es un rumor; tres alumnos
> distintos en el mismo lugar ya son una señal; y si la comunidad lo verifica
> con 5 votos, es un hecho.** Por eso alimenta a los Pilares 2 y 3: noticia +
> reportes agrupados = Roja.

## 1. Definición en U1/U2 (no se cambia)

- Pilar 5 (U1): captura de evidencia fotográfica colaborativa de estudiantes en trayecto, con compresión y categorización automática.
- Trazabilidad: **OE5 Red Colaborativa** (crowdsourcing verificado) + HDU-07/RF-10 + CU-06 (validación comunitaria).
- Código U2: MS-05 `createCollaborativeReport` — geocerca Maipú, EXIF depurado, estado inicial `EN_VALIDACION`, voto inicial = 1.
- Tabla U2 `reportes_colaborativos`: categorías `ANEGAMIENTO`, `METRO_CERRADO`, `BARRICADA_PROTESTA`, `ACCIDENTE_VESPUCIO`, `CORTE_SERVICIO`; foto en WebP sin metadatos; GPS; votos a favor/en contra.
- Validación U2 (CU-06): **5 confirmaciones netas** de usuarios verificados distintos → `VERIFICADO_COMUNIDAD` (marcador rojo + aviso a Operaciones); **3 negativos netos** → `DESCARTADO_FALSA_ALARMA`; anti-spam (misma IP/huella en <10 s se anula).

## 2. Qué hay hoy en implementación

- VPS: **implementado 12-dic-2026** — tabla `reportes_colaborativos` creada (con `distancia_sede_m`, `exif_depurado`, `imagen_anonimizada`) y motor `evaluaciones_pilar5`; el conteo de agrupados ya alimenta a Pilares 2 y 3.
- No hay registro de alumnos todavía: sin la app Android la tabla nace vacía y el Pilar 5 cuenta 0 (declarado como limitación, nunca como dato falso).

## 3. Cómo se agrupa un reporte (definición operativa propuesta)

Dos reportes se consideran **el mismo incidente** si cumplen las tres condiciones dentro de una ventana de **3 h**:

1. **Misma categoría** (p. ej. `BARRICADA_PROTESTA`).
2. **Mismo lugar**: misma zona crítica (Pajaritos, Metro Bueras/Plaza Maipú, Vespucio Sur, Camino a Melipilla) según el GPS dentro de la geocerca.
3. **Usuarios distintos**: se cuenta solo un reporte por alumno en el grupo (anti-duplicado y anti-spam de CU-06).

Solo cuentan reportes con **foto y EXIF depurado** y dentro de la geocerca de Maipú: un reporte sin evidencia no suma al grupo.

Dos exigencias de privacidad y trazabilidad (regla del proyecto, 12-dic-2026):

4. **Distancia capturada:** al crear el reporte, la app calcula la distancia en metros desde el GPS de la foto hasta la sede/el punto crítico (`distancia_sede_m`) y la guarda. Sirve para asignar la zona del grupo y auditar que el reporte realmente viene del lugar que declara.
5. **Rostros y patentes borrosos por IA:** antes de almacenar/publicar, un paso de IA **difumina rostros y placas patentes** de la imagen (`imagen_anonimizada=true`); un reporte sin ese paso **no suma al grupo**. Fundamento: la **Ley 21.719 de Protección de Datos Personales de Chile** — un rostro identificable es dato biométrico sensible; el sistema trabaja con la imagen ya anonimizada (y sin EXIF), nunca con la foto cruda visible para otros alumnos.

## 4. Regla decidida para el Pilar 5 (aprobada por el alumno)

| Nivel del pilar | Condición |
|---|---|
| 🟢 Verde | Sin grupos con ≥3 alumnos distintos ni reportes verificados vigentes (ventana 3 h) |
| 🟡 Amarilla | **≥3 alumnos distintos** reportan el mismo incidente agrupado (misma categoría + lugar, ≤3 h), con foto |
| 🔴 Roja | **≥1 reporte `VERIFICADO_COMUNIDAD` vigente** (≥5 votos netos de usuarios distintos, ≤3 h): la comunidad ya validó el hecho |
| ⚪ Sin datos | API de reportes sin heartbeat hace >60 min (cuando exista la app; hoy la BD responde y cuenta 0, declarado como limitación) |

- Un reporte descartado por la comunidad (3 negativos netos) **no suma** a ningún grupo.
- Este pilar **no suspende solo**: su salida alimenta la corroboración de Pilares 2–3 y genera prealerta para el Botón 1.
- Ventana de 3 h igual que Pilares 2–3, por consistencia: pasado ese plazo, el grupo se disuelve y el nivel baja en la siguiente evaluación.

**Alternativa considerada:** exigir verificación de la comunidad (5 votos) para todo nivel sobre Verde. Se rechaza: obligaría a esperar votos mientras el incidente ya lo reportaron 3 personas en terreno; la agrupación temprana es justamente la señal temprana que busca el sistema.

## 5. Ejemplos

- 1 alumno sube foto de barricada en Pajaritos → **Verde** (rumor, se muestra en validación).
- 3 alumnos distintos suben fotos de la misma barricada en ≤3 h → **Amarilla** (señal corroborada por agrupación).
- El reporte suma 5 confirmaciones netas → **Roja** (hecho verificado por la comunidad).
- Noticia de accidente + este grupo de 3 → **Pilar 3 en Roja** (corroboración cruzada, regla ya cableada).
- 3 votos en contra netos → reporte `DESCARTADO`, no cuenta.

## 6. Implementación en el VPS (plan, tras aprobar)

- Crear la tabla `reportes_colaborativos` del diseño U2 en PostgreSQL del VPS (sin usuarios reales aún: la tabla nace vacía, a la espera de la API/app).
- Motor MS-02: función pura `evaluar_pilar5(verificados_vigentes, agrupados_max, edad_heartbeat_min)` + tabla `evaluaciones_pilar5`; conectar el conteo real de agrupados a `evaluaciones_pilar2/3` (reemplaza el `reportes=0` fijo).
- La creación de reportes real llegará con la API + app Android (MS-05): hoy esto implementa el **lado servidor** (tabla, agrupación y semáforo), honesto y auditable.

## 7. Simulador y siguiente paso

- **HTML simulador de laboratorio construido** en `docs/u3/lab/simulador_pilar5_reportes.html` (no forma parte del entregable).
- **Implementado en el VPS (12-dic-2026):** tabla `reportes_colaborativos` según §3 (distancia + imagen anonimizada obligatoria para contar: rostros/patentes difuminados por IA, Ley 21.719), función `evaluar_pilar5` + `evaluaciones_pilar5`, y conteo real de agrupados conectado a Pilares 2 (`BARRICADA_PROTESTA`/`METRO_CERRADO`) y 3 (`ACCIDENTE_VESPUCIO`). La creación de reportes llegará con la API/app (MS-05); el heartbeat fino de la API se conecta en esa etapa.
- **Verificación de la foto con IA (acuerdo 12-dic-2026):** la foto solo cuenta como evidencia si la IA —antes de publicar— comprueba que es real, que fue tomada en ese momento y lugar, y que coincide con lo declarado; detalle completo y conexión con Cloudflare Workers AI en `docs/u3/PILAR5_IA_VERIFICACION.md`. Columnas `ia_estado/ia_confianza/ia_motivo/foto_hash_sha256/foto_capturada_at/verificacion_json` ya aplicadas en el VPS; el Worker se implementa con la app.
