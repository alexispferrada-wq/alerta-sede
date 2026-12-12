# PILAR 4 — NOTICIAS Y ALERTAS OFICIALES (Análisis y decisión)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Estado: **DECIDIDA** — regla de §5 aprobada por el alumno el 12-dic-2026 (tras descartar ReliefWeb por exigir appname aprobada).
> Todo el trabajo del proyecto se versiona en este repositorio (evaluación 3.1.3.6 / 3.1.4.8).

## Resumen para defender (memoriza esto)

> **Pilar 4 es la autoridad: no necesita corroboración.** Si SENAPRED declara
> Alerta Roja comunal, el pilar va a Rojo de inmediato (así está en tu código U2).
> Si declara Amarilla, el pilar va a Amarilla. La diferencia con los Pilares 2–3:
> ellos son *señal*, este es *fuente oficial*.

## 1. Definición en U1/U2 (no se cambia)

- Pilar 4 (README/U1): alertas SENAPRED (Alerta Temprana Amarilla), cortes de suministro Enel o agua potable comunal SMAPA, y comunicados comunales de Maipú.
- Trazabilidad: **OE2 / RF02 Ingesta Multi-Riesgo** (Must Have) + HDU-02.
- Código U2: `senapred_alerta_roja` gatilla severidad **ROJA directa** — la única fuente con ese peso en el diseño original.

## 2. Qué hay hoy en implementación

- VPS: **implementado 12-dic-2026** — servicio `alerta-oficiales` horario: GDACS RSS → `alertas_oficiales` (191 eventos en la primera corrida; 0 relevantes en Chile) y timebox SENAPRED con heartbeat `sin_extraccion`.
- Motor del servidor: evalúa el Pilar 4 en cada ciclo (`evaluaciones_pilar4`); primera evaluación con fuente fresca en **VERDE**. Función pura probada con 7 casos.

## 3. Fuentes oficiales probadas (12-dic-2026)

| Fuente | Prueba | Resultado |
|---|---|---|
| **GDACS RSS** (desastres global, ONU/UE) | GET `gdacs.org/xml/rss.xml` | ✅ 200, ~583 KB. JSON/RSS parseable, sin clave |
| **SENAPRED** (web alertas vigentes) | GET página pública | ⚠️ 200 pero sin texto de alertas extraíble por fetch simple (357 KB, probable render JS/redirección, 0 coincidencias “alerta amarilla/roja”) |
| **ReliefWeb API** v2 | GET/POST de prueba (12-dic, re-verificado) | ❌ **403 `AccessDenied`**: exige una `appname` **aprobada por ReliefWeb** (solicitud por correo); el nombre inventado no está aprobado. Además el formato de campos dio 400. Descartada para este plazo: GDACS cubre la misma función sin clave |
| **Enel / SMAPA** | — | Sin API pública simple conocida: se tratan como señal por noticias + confirmación de Operaciones |

Conclusión: **GDACS es capturable hoy**; SENAPRED requiere dedicarle una prueba de scraping acotada (timebox) y, si falla, ingreso manual validado por Operaciones en la consola. Ninguna de las dos exige cuenta paga.

## 4. Riesgos y controles

- **Relevancia:** GDACS es global. Control: solo cuentan eventos en **Chile** con impacto potencial en la Región Metropolitana/sede; el resto se guarda pero no gatilla.
- **Vigencia:** una alerta oficial no expira a las 3 h como una protesta: **rige hasta que la autoridad la levanta**. Control: el motor usa el estado vigente de la última captura oficial, no solo la fecha de publicación.
- **SENAPRED frágil:** si el scraping falla, el pilar no debe fingir Verde. Control: estado **Sin datos/parcial** si la fuente oficial no se pudo verificar (ver §5).

## 5. Regla decidida para el Pilar 4 (aprobada por el alumno)

| Nivel del pilar | Condición |
|---|---|
| 🟢 Verde | Sin alerta oficial vigente relevante (SENAPRED sin Amarilla/Roja comunal; GDACS sin evento Chile/RM vigente) |
| 🟡 Amarilla | SENAPRED **Alerta Amarilla** comunal vigente, **o** GDACS naranja/rojo en Chile con relevancia RM, **o** corte masivo Enel/SMAPA confirmado en el sector de la sede |
| 🔴 Roja | SENAPRED **Alerta Roja** comunal (directa, sin corroboración — criterio U2) |
| ⚪ Sin datos | Capturador oficial sin respuesta >120 min (su ciclo es horario, distinto a los 60 min de noticias) |

- Vigencia: la alerta manda hasta que la fuente la levanta; al levantarse, el pilar baja de nivel en la siguiente evaluación.
- El nivel no suspende por sí solo: genera prealerta para revisión y Botón 1.

**Alternativa considerada:** exigir corroboración como en Pilares 2–3. Se rechaza: retrasaría una alerta que ya viene de la autoridad competente, contradiciendo el diseño U2 (`senapred_alerta_roja` → ROJA).

## 6. Captura en el VPS (plan)

- Extender el servicio `noticias` (o un ciclo horario dentro de él) con:
  - **GDACS RSS** cada 60 min → tabla `alertas_oficiales` (fuente=GDACS, nivel, país/zona, evento, vigencia, `raw_json`).
  - **SENAPRED**: intento de extracción acotado; si no es estable, registro manual validado por Operaciones (fuente=SENAPRED_MANUAL, con usuario y hora en auditoría).
- Motor MS-02 evalúa este pilar desde `alertas_oficiales`, separado de la tabla `noticias` de señales (Pilares 2–3).

## 7. Ejemplos

- SENAPRED sin alertas para Maipú + GDACS sin evento Chile → **Verde**.
- SENAPRED declara Alerta Temprana Amarilla para Maipú por sistema frontal → **Amarilla** inmediata, aunque no esté lloviendo aún en la sede.
- SENAPRED declara Alerta Roja comunal → **Roja** inmediata (Botón 1 revisa de todos modos).
- Capturador oficial caído 3 h → **Sin datos**, nunca Verde por defecto.

## 8. Simulador y siguiente paso

- **HTML simulador de laboratorio construido** en `docs/u3/lab/simulador_pilar4_noticias.html` (no forma parte del entregable): nivel SENAPRED (ninguna/amarilla/roja), GDACS Chile relevante, corte Enel/SMAPA confirmado y antigüedad de la fuente.
- **Implementado en el VPS (12-dic-2026):** `alerta-oficiales` cada 60 min (GDACS upsert por `clave`=guid + heartbeat `GDACS_PING`; SENAPRED timebox → heartbeat `sin_extraccion` cuando no hay extracción concluyente). Motor con la regla de §5 en `evaluaciones_pilar4` (primera evaluación fresca: **VERDE**). Ingreso manual de Operaciones: fila `fuente='SENAPRED_MANUAL'` con `nivel_origen` AMARILLA/ROJA (y `NINGUNA` para levantarla). Corte Enel/SMAPA confirmado queda en `false` hasta conectar esa confirmación.
