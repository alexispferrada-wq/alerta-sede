# PILAR 1 — LLUVIA Y EVENTOS CLIMÁTICOS (Análisis y decisión)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Estado: **DECIDIDA — Modelo «2 relojes»** (adoptado el 12-dic-2026 por delegación del alumno; ver §4).
> Todo el trabajo del proyecto se versiona en este repositorio (evaluación 3.1.3.6 / 3.1.4.8).

## Resumen para defender (memoriza esto)

> **Pilar 1 mira 2 relojes: AHORA (intensidad) y HOY (acumulado 24 h). El pilar toma el peor de los dos.**
> - 🟢 Verde: ahora < 5 mm/h y hoy < 20 mm
> - 🟡 Amarilla: ahora > 5 mm/h **o** hoy ≥ 20 mm
> - 🔴 Roja: ahora ≥ 12 mm/h **o** hoy ≥ 40 mm
> - ⚪ Sin datos: última muestra hace > 30 min (nunca Verde por defecto)

## 1. Qué se mide hoy (implementación real en VPS)

- Fuente: **Open-Meteo Forecast API**, sin API key, coordenadas INACAP Sede Maipú (-33.5098, -70.7574).
- Capturador en VPS `trackvps` (Docker, `alerta-capturador`): consulta cada 5 minutos; la API entrega dato nuevo cada ~15 minutos. La PK `ts` deduplica.
- Variables guardadas en PostgreSQL (`capturas`): `temp_c`, `hum_pct`, `prec_mm`, `lluvia_mm`, `viento_kmh`, `rafagas_kmh`, `raw_json` (JSONB), `source`.
- Según documentación oficial Open-Meteo, en `current` con `interval=900`, `precipitation` es la **suma de los últimos 15 minutos** (mm/15 min). Intensidad aprox. mm/h = valor × 4.
- Serie real al 12-dic-2026: máximo 1,08 mm/15 min ≈ **4,32 mm/h** → bajo el umbral de 5 mm/h.

## 2. Umbrales existentes en el proyecto (U1/U2) — a unificar

| Fuente | Umbral | Métrica |
|---|---|---|
| Informe U1, OE2 | > 5,0 mm/h | Intensidad (disparo preventivo) |
| Código U2 `alertaEngine.mjs` | > 5,0 mm/h Amarilla · ≥ 12,0 mm/h Roja | Intensidad |
| Informe U1, HDU-02 | ≥ 40 mm en 24 h = Rojo (ej. proyección 45 mm) | Acumulado 24 h |
| Informe U2, CU-01 | > 15 mm en 3 h (o Metro cerrado) | Acumulado 3 h |
| Pantalla Stitch U2 (detalle rojo) | 6,4 mm/h marcado crítico, umbral ≥ 5,0 mm/h | Intensidad |

## 3. Limitaciones que se deben declarar (defensa)

- Open-Meteo es salida de **modelo meteorológico** interpolado a la coordenada, **no** un pluviómetro físico en la sede.
- La precipitación por sí sola no mide el anegamiento real en Paso Santa Elena / Segunda Transversal: se corrobora con Pilar 4 (SENAPRED/noticias) y Pilar 5 (reportes con foto).
- Sin datos recientes (>30 min) el pilar debe mostrar **“Sin datos”**, nunca Verde por defecto.

## 4. Regla decidida para el Pilar 1 — Modelo «2 relojes»

| Nivel del pilar | Condición |
|---|---|
| 🟢 Verde | Intensidad ≤ 5 mm/h **y** acumulado 24 h < 20 mm |
| 🟡 Amarilla | Intensidad > 5 mm/h **o** acumulado 24 h ≥ 20 mm* |
| 🔴 Roja | Intensidad ≥ 12 mm/h **o** acumulado 24 h ≥ 40 mm |
| 📴 Sin datos | Última muestra > 30 min |

\* El umbral 20 mm/24 h para Amarilla es **propuesta U3** (mitad del rojo de HDU-02, para anticipar revisando el detalle antes de la crisis). El viento es informativo y no cambia el color por sí solo. El acumulado 3 h de U2/CU-01 (>15 mm) queda como antecedente informativo, **no gatilla por sí solo** en este modelo simplificado — la regla usa solo 2 relojes: **ahora** (intensidad) y **hoy** (acumulado 24 h).

Ejemplos:
- Serie real capturada (máx. 4,32 mm/h aprox.): **Verde**.
- **4 mm/h en 1 hora, sola:** **Verde** (lluvia moderada; no es emergencia por sí sola). Si se mantiene por horas y el acumulado llega a 40 mm/24 h → **Roja por acumulado**.
- Ejemplo Stitch 6,4 mm/h: **Amarilla** (Pilar 1).
- **20 mm/h:** **Roja inmediata** por intensidad (≥12 mm/h), aunque el acumulado del día aún sea bajo.
- Ejemplo U1 45 mm en 24 h: **Roja** (Pilar 1), aunque la intensidad haya bajado.

## 5. Simulador y siguiente paso

- **HTML simulador de laboratorio construido** en `docs/u3/lab/simulador_pilar1_lluvia.html` (no forma parte del entregable). Controles: precipitación 15 min (intensidad), acumulado 24 h, ráfagas (informativo) y antigüedad de la muestra. Presets: real, Stitch 6,4 mm/h, HDU-02 45 mm/24 h, prototipo 14,2 mm/h y borde 5,0 mm/h.
- **Motor implementado en el VPS (12-dic-2026):** el capturador (`infra/vps/capturador/capturar_clima_pg.py`) evalúa esta regla en cada ciclo y guarda el resultado en la tabla `evaluaciones_pilar1` (historial auditable). Primera evaluación real: muestra 2026-12-12T13:30, intensidad 0,12 mm/h, acumulado 24 h 14,41 mm → **VERDE**. Función pura `evaluar_pilar1()` probada en el contenedor con 8 casos (4,0 / 5,0 / 5,1 / 6,4 / 12,0 / 14,2 mm/h; 45 mm/24 h; sin datos a los 31 min): todos correctos.
