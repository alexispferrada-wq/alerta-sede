#!/usr/bin/env python3
"""
ALERTA SEDE (TIHV43 — Unidad 3) · MS-02 Ingesta (componente clima) + semáforo Pilar 1.

Cada 5 minutos consulta Open-Meteo (coordenadas INACAP Sede Maipú) y:
  1) Guarda la muestra en PostgreSQL (`capturas`, con payload crudo en JSONB).
  2) Evalúa el Pilar 1 (Lluvia) con el Modelo «2 relojes» decidido:
       AHORA  = intensidad (precipitación últimos 15 min × 4 ≈ mm/h)
       HOY    = acumulado 24 h (suma de precipitaciones de la ventana)
     🟢 Verde:    intensidad < 5 mm/h y acumulado < 20 mm
     🟡 Amarilla: intensidad > 5 mm/h o acumulado ≥ 20 mm
     🔴 Roja:     intensidad ≥ 12 mm/h o acumulado ≥ 40 mm
     ⚪ Sin datos: última muestra hace > 30 minutos
     El nivel del pilar es el peor de ambos relojes. El viento es solo informativo.
     Resultado guardado en `evaluaciones_pilar1` (historial auditable).
Credenciales solo por variables de entorno. Sin secretos en código.
"""
import json
import os
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import psycopg
from psycopg.types.json import Jsonb

URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=-33.5098&longitude=-70.7574"
    "&current=temperature_2m,relative_humidity_2m,precipitation,rain,"
    "wind_speed_10m,wind_gusts_10m"
    "&timezone=America/Santiago"
)
INTERVALO_SEG = 300  # 5 minutos
SANTIAGO = ZoneInfo("America/Santiago")

SCHEMA = """
CREATE TABLE IF NOT EXISTS capturas (
    ts          TEXT PRIMARY KEY,
    temp_c      DOUBLE PRECISION,
    hum_pct     DOUBLE PRECISION,
    prec_mm     DOUBLE PRECISION,
    lluvia_mm   DOUBLE PRECISION,
    viento_kmh  DOUBLE PRECISION,
    rafagas_kmh DOUBLE PRECISION,
    raw_json    JSONB,
    source      TEXT NOT NULL DEFAULT 'open-meteo-current',
    captured_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_capturas_ts ON capturas (ts);

CREATE TABLE IF NOT EXISTS evaluaciones_pilar1 (
    id            BIGSERIAL PRIMARY KEY,
    evaluated_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    sample_ts     TEXT,
    intensidad_mm_h DOUBLE PRECISION,
    acum24_mm       DOUBLE PRECISION,
    nivel           TEXT NOT NULL,
    motivo          TEXT
);
"""


def evaluar_pilar1(intensidad_mm_h, acum24_mm, edad_muestra_min):
    """Función pura: misma regla que el simulador. Retorna (nivel, motivo)."""
    if edad_muestra_min is None or edad_muestra_min > 30:
        return "SIN_DATOS", "Última muestra hace más de 30 min (o no hay datos): no se afirma Verde."
    if intensidad_mm_h is not None and intensidad_mm_h >= 12:
        return "ROJA", f"Intensidad {intensidad_mm_h:.2f} mm/h ≥ 12 mm/h."
    if acum24_mm is not None and acum24_mm >= 40:
        return "ROJA", f"Acumulado 24 h {acum24_mm:.2f} mm ≥ 40 mm."
    if intensidad_mm_h is not None and intensidad_mm_h > 5:
        return "AMARILLA", f"Intensidad {intensidad_mm_h:.2f} mm/h > 5 mm/h."
    if acum24_mm is not None and acum24_mm >= 20:
        return "AMARILLA", f"Acumulado 24 h {acum24_mm:.2f} mm ≥ 20 mm."
    return "VERDE", "Sin umbrales superados (intensidad < 5 mm/h y acumulado < 20 mm)."


def conectar():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ.get("PGPORT", "5432"),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
        connect_timeout=10,
    )


def capturar(conn):
    with urllib.request.urlopen(URL, timeout=15) as r:
        data = json.load(r)
    cur = data["current"]
    with conn.cursor() as db:
        db.execute(SCHEMA)
        db.execute(
            """
            INSERT INTO capturas
                (ts, temp_c, hum_pct, prec_mm, lluvia_mm, viento_kmh, rafagas_kmh, raw_json, source)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (ts) DO NOTHING
            """,
            (
                cur["time"],
                cur["temperature_2m"],
                cur["relative_humidity_2m"],
                cur["precipitation"],
                cur["rain"],
                cur["wind_speed_10m"],
                cur["wind_gusts_10m"],
                Jsonb(cur),
                "open-meteo-current",
            ),
        )
    conn.commit()
    print(f"OK captura {cur['time']} | temp={cur['temperature_2m']}C | prec={cur['precipitation']}mm", flush=True)
    return cur


def evaluar_y_guardar(conn):
    """Evalúa el Pilar 1 con la última muestra y la ventana de 24 h ya persistidas."""
    with conn.cursor() as db:
        db.execute("SELECT ts, prec_mm FROM capturas ORDER BY ts DESC LIMIT 1")
        ultima = db.fetchone()
        if not ultima:
            nivel, motivo = evaluar_pilar1(None, None, None)
            db.execute(
                "INSERT INTO evaluaciones_pilar1 (sample_ts, intensidad_mm_h, acum24_mm, nivel, motivo) VALUES (%s,%s,%s,%s,%s)",
                (None, None, None, nivel, motivo),
            )
            conn.commit()
            return nivel, motivo
        ts_str, prec_mm = ultima
        ts_muestra = datetime.fromisoformat(ts_str)
        desde = (ts_muestra - timedelta(hours=24)).isoformat(timespec="minutes")
        db.execute("SELECT COALESCE(SUM(prec_mm),0) FROM capturas WHERE ts >= %s AND ts <= %s", (desde, ts_str))
        acum24 = float(db.fetchone()[0])
        intensidad = (float(prec_mm) * 4) if prec_mm is not None else None
        ahora_stgo = datetime.now(timezone.utc).astimezone(SANTIAGO).replace(tzinfo=None)
        edad_min = (ahora_stgo - ts_muestra).total_seconds() / 60
        nivel, motivo = evaluar_pilar1(intensidad, acum24, edad_min)
        db.execute(
            "INSERT INTO evaluaciones_pilar1 (sample_ts, intensidad_mm_h, acum24_mm, nivel, motivo) VALUES (%s,%s,%s,%s,%s)",
            (ts_str, intensidad, acum24, nivel, motivo),
        )
    conn.commit()
    print(f"SEMAFORO P1 {nivel} | intensidad={intensidad} mm/h | acum24={acum24:.2f} mm | muestra={ts_str} (hace {edad_min:.0f} min)", flush=True)
    return nivel, motivo


def main():
    while True:
        try:
            with conectar() as conn:
                capturar(conn)
                evaluar_y_guardar(conn)
        except Exception as exc:  # nunca morir: reintenta al próximo ciclo
            print(f"ERROR captura/evaluación: {exc}", flush=True)
        time.sleep(INTERVALO_SEG)


if __name__ == "__main__":
    main()
