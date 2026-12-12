# PILAR 3 — ACCIDENTES DE TRÁNSITO (Análisis y decisión)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Estado: **DECIDIDA** — regla de §5 aprobada por el alumno el 12-dic-2026.
> Todo el trabajo del proyecto se versiona en este repositorio (evaluación 3.1.3.6 / 3.1.4.8).

## Resumen para defender (memoriza esto)

> **Pilar 3 es señal corroborada, igual que el Pilar 2, pero el evento es un accidente.**
> 1 señal creíble en un eje crítico = Amarilla. Señal confirmada (2 fuentes o
> pista cortada confirmada por Operaciones) = Roja. El impacto se mide por
> congestión extrema (>45 min, definición U1).

## 1. Definición en U1/U2 (no se cambia)

- Pilar 3 (README/U1): detección de colisiones en ejes neurálgicos — **Autopista Américo Vespucio Sur c/Pajaritos** y **Camino a Melipilla** — que provocan congestión extrema (>45 min).
- Trazabilidad: **OE2 / RF02 Ingesta Multi-Riesgo** (Must Have) + HDU-02. Categoría de reporte de alumno en U2: *Accidente de Tránsito* (CU-05).
- Diseño Stitch U2 (vialidad): corte de eje como condición crítica de vialidad, con detalle por pilar para Operaciones.

## 2. Qué hay hoy en implementación

- `src/microservices/alertaEngine.mjs` (U2) **no evalúa accidentes**: solo lluvia/Metro/SENAPRED.
- En el VPS, el capturador de noticias (Pilar 2) consulta por protestas/cortes de Metro — **no tiene consultas de accidentes** ni la palabra accidente/choque/colisión en sus eventos. El Pilar 3 hoy no captura nada.

## 3. Fuentes reales probadas (12-dic-2026)

Google News RSS (gratis, sin clave), total vs. últimas 72 h:

| Consulta | Total | Últimas 72 h |
|---|---:|---:|
| accidente Vespucio Sur | 100 | 0 |
| choque Pajaritos Maipú | 46 | **2** |
| colisión Camino a Melipilla | 53 | 0 |
| accidente Maipú tránsito | 100 | 2 |

**Caso real detectado (ejemplo para el informe):**
- 11-dic-2026 19:15 GMT — “Colisión en Pajaritos con Las Parcelas restringe el corredor de buses hacia el norte”.
- 12-dic-2026 01:06 GMT — “Choque entre dos buses en Av. Pajaritos con Las Parcelas mantiene pista cortada en Maipú”.
- 10-dic-2026 14:19 GMT — “Choque entre camión 3/4 y bus RED en Maipú deja dos personas atrapadas”.

Lectura: a diferencia del Pilar 2, aquí **sí hay señal reciente**. El primer titular habría puesto el pilar en **Amarilla**; el segundo medio independiente (pista cortada) la habría llevado a **Roja** en ese momento. Horas después expira si no hay novedades.

- No se encontró una API de tránsito oficial chilena, gratuita y usable sin clave (UOCT/redes sociales no tienen API pública simple). Por eso la regla usa la misma señal corroborada del Pilar 2 + reportes de alumnos (Pilar 5).

## 4. Riesgos y controles

- **Ruido:** titulares viejos o accidentes fuera de los ejes críticos. Control: exigir eje crítico + palabra de accidente/corte + fecha reciente (≤2 h para Amarilla).
- **Duplicación:** 2 titulares del mismo accidente no son 2 accidentes: cuentan como **2 fuentes del mismo incidente** (eso es justamente la confirmación, no doble conteo).
- **Duración:** un accidente “menor” se despeja en minutos; uno con pista cortada dura horas. Control: expiración a las 3 h sin señales nuevas.

## 5. Regla decidida para el Pilar 3 (aprobada por el alumno)

Ventana de análisis: señales de las últimas **3 horas** en ejes críticos (Vespucio Sur c/Pajaritos, Camino a Melipilla, Av. Pajaritos).

| Nivel del pilar | Condición |
|---|---|
| 🟢 Verde | Sin señales recientes en ejes críticos |
| 🟡 Amarilla | 1 señal creíble: noticia reciente (≤2 h) de accidente/colisión/pista cortada en eje crítico, **o** ≥3 alumnos distintos reportando el mismo accidente agrupado (Pilar 5) |
| 🔴 Roja | Señal confirmada: 2 fuentes independientes (2 medios, o noticia + reportes agrupados ≥3), **o** Operaciones confirma pista cortada / congestión extrema (>45 min) |
| ⚪ Sin datos | Fuente de noticias caída >60 min (misma medición que Pilar 2) |

- El nivel no suspende por sí solo: genera prealerta para revisión y Botón 1.
- Al expirar (3 h sin señales), el pilar vuelve a Verde: el accidente se despejó o no se confirmó.

**Alternativa considerada:** exigir siempre confirmación de Operaciones para Roja (más segura, pero tardía: en el caso real de Pajaritos, la confirmación periodística llegó antes que cualquier validación interna).

## 6. Captura en el VPS (plan)

- Extender el servicio `noticias` (ya desplegado) con las consultas de accidentes probadas arriba y palabras de evento: *accidente, choque, colisión, pista cortada*.
- La columna `consulta` ya distingue el origen; el motor cuenta señales recientes por tipo de evento (protests vs. accidentes) sin tablas nuevas.
- Implementar `evaluaciones_pilar3` con la misma función pura testeable de los Pilares 1–2.

## 7. Ejemplos (con el caso real)

- Hoy 12-dic tarde: el accidente de Pajaritos/Las Parcelas ya expiró (>3 h) → Pilar 3 **Verde** (salvo novedades).
- Si mañana sale 1 titular “accidente en Vespucio Sur” hace 30 min: **Amarilla**.
- Si un segundo medio confirma “pista cortada”: **Roja**.
- 15 fotos de alumnos del mismo choque, sin noticia: **Amarilla** (1 señal agrupada, igual que Pilar 2).

## 8. Simulador y siguiente paso

- **HTML simulador de laboratorio construido** en `docs/u3/lab/simulador_pilar3_accidentes.html` (no forma parte del entregable): señal de noticia, medios distintos, reportes agrupados, confirmación de Operaciones y antigüedad de la fuente. Incluye el preset del caso real Pajaritos/Las Parcelas (2 medios → Roja).
- **Implementado en el VPS (12-dic-2026):** el capturador de noticias ahora consulta también por accidentes (`accidente Vespucio Sur`, `choque Pajaritos Maipú`, `colisión Camino a Melipilla`, `accidente Maipú tránsito`) con palabras de evento accidente/choque/colisión/pista cortada. Total en tabla `noticias`: 488 (261 por consultas de accidentes en la primera corrida). El motor evalúa el Pilar 3 en cada ciclo (`evaluaciones_pilar3`): primera evaluación con fuente fresca en **VERDE** (0 recientes ≤2 h; el caso Pajaritos/Las Parcelas ya expiró). Función pura probada en contenedor con 7 casos: todos correctos. Los reportes agrupados quedan en 0 hasta conectar la app (Pilar 5).
