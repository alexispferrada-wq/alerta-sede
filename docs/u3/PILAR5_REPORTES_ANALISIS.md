# PILAR 5 — REPORTES DE ALUMNOS EN TERRENO (Análisis y decisión)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Estado: **EN REVISIÓN** — regla propuesta en §4 pendiente de aprobación del alumno.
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

- VPS: los motores de Pilares 2 y 3 ya contemplan `reportes_agrupados`, pero va **fijo en 0**: aún no existe la app ni la tabla de reportes en la base del servidor.
- No hay registro de alumnos todavía: sin la app Android, el Pilar 5 cuenta 0 (declarado como limitación, nunca como dato falso).

## 3. Cómo se agrupa un reporte (definición operativa propuesta)

Dos reportes se consideran **el mismo incidente** si cumplen las tres condiciones dentro de una ventana de **3 h**:

1. **Misma categoría** (p. ej. `BARRICADA_PROTESTA`).
2. **Mismo lugar**: misma zona crítica (Pajaritos, Metro Bueras/Plaza Maipú, Vespucio Sur, Camino a Melipilla) según el GPS dentro de la geocerca.
3. **Usuarios distintos**: se cuenta solo un reporte por alumno en el grupo (anti-duplicado y anti-spam de CU-06).

Solo cuentan reportes con **foto y EXIF depurado** y dentro de la geocerca de Maipú: un reporte sin evidencia no suma al grupo.

## 4. Regla propuesta para el Pilar 5 (pendiente de aprobación)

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

Simulador HTML de laboratorio del Pilar 5 (alumnos distintos agrupados, votos netos, antigüedad del grupo) → tras tu aprobación, implementar tabla + motor en el VPS.
