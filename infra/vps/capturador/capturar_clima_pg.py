#!/usr/bin/env python3
"""
ALERTA SEDE (TIHV43 — Unidad 3)
Capturador multi-riesgo (clima) para el VPS.

Cada 5 minutos consulta Open-Meteo (coordenadas INACAP Sede Maipú) y guarda
la muestra en PostgreSQL:
  - columnas relacionales tipadas (temperatura, humedad, precipitación, viento)
  - columna JSONB con el payload crudo completo de la API

La API entrega datos nuevos cada ~15 minutos; la clave primaria por timestamp
evita duplicar la misma muestra si el capturador corre cada 5 minutos.
Credenciales solo por variables de entorno (PGHOST/PGUSER/...). Sin secretos en código.
"""
import json
import os
import time
import urllib.request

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
"""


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
    with conn.cursor() as curdb:
        curdb.execute(SCHEMA)
        curdb.execute(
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
    with conn.cursor() as curdb:
        curdb.execute("SELECT COUNT(*) FROM capturas")
        total = curdb.fetchone()[0]
    print(
        f"OK captura {cur['time']} | temp={cur['temperature_2m']}C | "
        f"prec={cur['precipitation']}mm | total filas={total}",
        flush=True,
    )


def main():
    while True:
        try:
            with conectar() as conn:
                capturar(conn)
        except Exception as exc:  # nunca morir: reintenta al próximo ciclo
            print(f"ERROR captura: {exc}", flush=True)
        time.sleep(INTERVALO_SEG)


if __name__ == "__main__":
    main()
