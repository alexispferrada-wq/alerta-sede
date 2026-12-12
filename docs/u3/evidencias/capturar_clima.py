#!/usr/bin/env python3
"""
Captura datos reales de Open-Meteo para INACAP Sede Maipú y los guarda en SQLite.
Se ejecuta cada 5 minutos (automation). Base: ~/alerta-sede/docs/u3/evidencias/capturas_clima.db
"""
import json
import os
import sqlite3
import urllib.request

DB = os.path.expanduser("~/alerta-sede/docs/u3/evidencias/capturas_clima.db")
URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=-33.5098&longitude=-70.7574"
    "&current=temperature_2m,relative_humidity_2m,precipitation,rain,wind_speed_10m,wind_gusts_10m"
    "&timezone=America/Santiago"
)

def capturar():
    with urllib.request.urlopen(URL, timeout=15) as r:
        data = json.load(r)
    cur = data["current"]
    conn = sqlite3.connect(DB)
    conn.execute(
        "CREATE TABLE IF NOT EXISTS capturas ("
        "ts TEXT PRIMARY KEY, temp_c REAL, hum_pct REAL, prec_mm REAL, "
        "lluvia_mm REAL, viento_kmh REAL, rafagas_kmh REAL)"
    )
    conn.execute(
        "INSERT OR IGNORE INTO capturas VALUES (?,?,?,?,?,?,?)",
        (
            cur["time"],
            cur["temperature_2m"],
            cur["relative_humidity_2m"],
            cur["precipitation"],
            cur["rain"],
            cur["wind_speed_10m"],
            cur["wind_gusts_10m"],
        ),
    )
    conn.commit()
    n = conn.execute("SELECT COUNT(*) FROM capturas").fetchone()[0]
    conn.close()
    return cur, n

if __name__ == "__main__":
    cur, n = capturar()
    print(f"OK captura {cur['time']} | temp={cur['temperature_2m']}°C | "
          f"prec={cur['precipitation']}mm | total filas={n}")
