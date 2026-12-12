# PILAR 2 — PROTESTAS Y MANIFESTACIONES (Análisis y decisión)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Estado: **DECIDIDA** — regla de §5 aprobada por el alumno el 12-dic-2026.
> Todo el trabajo del proyecto se versiona en este repositorio (evaluación 3.1.3.6 / 3.1.4.8).

## Resumen para defender (memoriza esto)

> **Pilar 2 es señal, no sensor.** No existe una API oficial gratuita de protestas:
> el sistema captura noticias filtradas por lugar + evento, las corrobora con
> reportes de alumnos en terreno y recién ahí sube el nivel. La decisión de
> suspender siempre es humana (Botón 1).

## 1. Definición en U1/U2 (no se cambia)

- Pilar 2 (README/U1): monitoreo de desórdenes y bloqueos de calzada en **Av. Los Pajaritos, Estación Metro Santiago Bueras y Plaza de Maipú**, con interrupción de recorridos RED (buses 401 y 506).
- Trazabilidad: **OE2 / RF02 Ingesta Multi-Riesgo** (Must Have) + HDU-02 (panel único de incidentes).
- Diagnóstico U1: hoy el monitoreo es manual e informal (noticieros + WhatsApp de guardias, entrevista a Operaciones).

## 2. Qué hay hoy en implementación

- `src/microservices/alertaEngine.mjs` (U2) **no evalúa protestas**: su semáforo solo usa lluvia, Metro cerrado y SENAPRED roja. Tipo `PROTESTA_CORTE_VIAL` existe en el modelo, sin motor que lo dispare.
- En el VPS hoy solo se captura **clima** (Pilar 1). No existe aún capturador de noticias ni tabla de incidentes de protesta.

## 3. Fuentes reales probadas (12-dic-2026)

Google News RSS (gratis, sin clave), conteo total vs. últimas 72 h:

| Consulta | Total | Últimas 72 h | Lectura |
|---|---:|---:|---|
| protesta Maipú | 80 | **0** | Ruido histórico; sin frescura no gatilla |
| manifestación Maipú | 69 | **0** | Ídem |
| corte Av. Pajaritos | 61 | **0** | Ídem (ej. vieja: corrida familiar, corte de luz) |
| Metro Santiago Bueras cierre | 47 | 1 | Titular genérico de Línea 5 (10-dic): exige verificar estación |

- `metrodesantiago.cl` no respondió por curl en la prueba: **sin API oficial usable** por ahora.
- Conclusión: RSS sirve como **señal tardía de contexto**, no como detector en vivo. La corroboración en tiempo real viene del Pilar 5 (fotos de alumnos) y de la validación de Operaciones.

## 4. Riesgos y controles (por qué no gatillar con 1 titular)

- **Falsos positivos:** noticias viejas o de otros lugares (ej. "corte de Pajaritos" por una corrida). Control: exigir lugar crítico + palabra de evento + fecha reciente.
- **Falsos negativos:** una protesta real puede no salir en noticias por horas. Control: reportes agrupados de alumnos (Pilar 5) como señal independiente.
- **Sesgo político/mediático:** el titular no confirma magnitud. Control: Roja del pilar exige 2 fuentes independientes o confirmación de Operaciones.

## 5. Regla decidida para el Pilar 2 (aprobada por el alumno)

Ventana de análisis: señales de las **últimas 3 horas** en lugares críticos (Pajaritos, Metro Bueras, Plaza Maipú, radio ≤1,5 km de la sede).

| Nivel del pilar | Condición |
|---|---|
| 🟢 Verde | Sin señal reciente en lugares críticos |
| 🟡 Amarilla | 1 señal creíble: noticia reciente (≤2 h) con lugar + evento, **o** ≥3 alumnos distintos reportando el mismo incidente agrupado (Pilar 5) |
| 🔴 Roja | Señal confirmada: 2 fuentes independientes (noticia + reportes agrupados), **o** corte total confirmado por Operaciones |
| ⚪ Sin datos | Capturador de noticias detenido/falla de fuente >60 min (no afirmar Verde) |

- Expiración: sin señales nuevas por 3 h, el pilar vuelve a Verde (la protesta se dispersó o no se confirmó).
- El nivel del pilar **no suspende clases**: genera prealerta; el Administrador revisa el detalle y decide con Botón 1.

**Alternativa considerada:** Roja solo con confirmación humana de Operaciones (más segura jurídicamente, pero el pilar nunca llega a Rojo solo y el semáforo global pierde anticipación). Se recomienda la regla de arriba por equilibrio señal/confirmación.

## 6. Captura en el VPS (plan, compartido con Pilar 4)

- Nuevo capturador de noticias en el mismo VPS/Compose: poll cada 15 min a Google News RSS (consultas por lugar + evento) y GDACS/SENAPRED para Pilar 4.
- Nueva tabla `noticias` (fuente, título, enlace, fecha de publicación, `raw_json` JSONB, palabras clave detectadas).
- El motor MS-02 lee `noticias` + reportes agrupados (Pilar 5) y calcula este pilar. Sin cuentas ni API keys nuevas.

## 7. Ejemplos

- Noticia del 11-nov “Protesta de colectiveros en Plaza de Maipú” vista el 12-dic: **ignorada** (fuera de ventana) → no gatilla.
- 1 noticia fresca “corte total en Pajaritos” (≤2 h): **Amarilla** → Admin revisa.
- Misma noticia + 5 fotos de alumnos distintos en el mismo punto: **Roja** (confirmado) → prealerta prioritaria.
- 15 fotos del mismo incidente **sin** noticia: **Amarilla** por reportes agrupados (no Roja automática: falta fuente independiente o validación).

## 8. Simulador e implementación en el VPS

- **HTML simulador de laboratorio construido** en `docs/u3/lab/simulador_pilar2_protestas.html` (no forma parte del entregable): controles de señal de noticia, reportes agrupados de alumnos, confirmación de Operaciones y antigüedad de la fuente.
- **Implementado en el VPS (12-dic-2026):** servicio `noticias` (Google News RSS cada 15 min → tabla `noticias` con JSONB y marcas lugar/evento) y evaluación del Pilar 2 en el motor MS-02 (`evaluaciones_pilar2`). Verificación inicial: **222 noticias** capturadas, 104 con lugar+evento, **0 recientes (≤2 h)** → primera evaluación con fuente fresca en **VERDE**. Los reportes agrupados (Pilar 5) y la confirmación de Operaciones quedan en 0/false hasta conectar la app: la Roja automática por noticia+fotos aún no puede disparar.
