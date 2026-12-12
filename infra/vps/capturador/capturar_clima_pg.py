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

CREATE TABLE IF NOT EXISTS noticias (
    id            BIGSERIAL PRIMARY KEY,
    titulo        TEXT NOT NULL,
    enlace        TEXT NOT NULL UNIQUE,
    fuente        TEXT,
    publicado_at  TIMESTAMPTZ,
    consulta      TEXT NOT NULL,
    match_lugar   BOOLEAN NOT NULL DEFAULT FALSE,
    match_evento  BOOLEAN NOT NULL DEFAULT FALSE,
    raw_json      JSONB,
    captured_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_noticias_publicado ON noticias (publicado_at DESC);

CREATE TABLE IF NOT EXISTS evaluaciones_pilar2 (
    id                  BIGSERIAL PRIMARY KEY,
    evaluated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    noticias_recientes  INTEGER NOT NULL DEFAULT 0,
    reportes_agrupados  INTEGER NOT NULL DEFAULT 0,
    confirmacion_ops    BOOLEAN NOT NULL DEFAULT FALSE,
    nivel               TEXT NOT NULL,
    motivo              TEXT
);

CREATE TABLE IF NOT EXISTS evaluaciones_pilar3 (
    id                  BIGSERIAL PRIMARY KEY,
    evaluated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    noticias_recientes  INTEGER NOT NULL DEFAULT 0,
    medios_distintos    INTEGER NOT NULL DEFAULT 0,
    reportes_agrupados  INTEGER NOT NULL DEFAULT 0,
    confirmacion_ops    BOOLEAN NOT NULL DEFAULT FALSE,
    nivel               TEXT NOT NULL,
    motivo              TEXT
);

CREATE TABLE IF NOT EXISTS alertas_oficiales (
    id                  BIGSERIAL PRIMARY KEY,
    fuente              TEXT NOT NULL,
    nivel_origen        TEXT,
    titulo              TEXT,
    enlace              TEXT,
    clave               TEXT NOT NULL UNIQUE,
    evento_tipo         TEXT,
    pais                TEXT,
    iso3                TEXT,
    publicado_at        TIMESTAMPTZ,
    vigente_hasta       TIMESTAMPTZ,
    relevante_vigente   BOOLEAN NOT NULL DEFAULT FALSE,
    raw_json            JSONB,
    captured_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_oficiales_captured ON alertas_oficiales (captured_at DESC);

CREATE TABLE IF NOT EXISTS evaluaciones_pilar4 (
    id                  BIGSERIAL PRIMARY KEY,
    evaluated_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    senapred_nivel      TEXT,
    gdacs_relevantes    INTEGER NOT NULL DEFAULT 0,
    corte_confirmado    BOOLEAN NOT NULL DEFAULT FALSE,
    edad_fuente_min     DOUBLE PRECISION,
    nivel               TEXT NOT NULL,
    motivo              TEXT
);
"""

# Consultas del capturador de noticias, separadas por pilar (columna `consulta`).
CONSULTAS_PROTESTA = [
    "protesta Maipú",
    "manifestación Maipú",
    "corte Av. Pajaritos",
    "Metro Santiago Bueras cierre",
]
CONSULTAS_ACCIDENTE = [
    "accidente Vespucio Sur",
    "choque Pajaritos Maipú",
    "colisión Camino a Melipilla",
    "accidente Maipú tránsito",
]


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


def evaluar_pilar2(noticias_recientes, reportes_agrupados, confirmacion_ops, edad_fuente_min):
    """Función pura: regla decidida del Pilar 2 (señal corroborada). Retorna (nivel, motivo)."""
    if edad_fuente_min is None or edad_fuente_min > 60:
        return "SIN_DATOS", "Fuente de noticias sin responder hace más de 60 min: no se afirma Verde."
    if confirmacion_ops:
        return "ROJA", "Operaciones confirmó el corte en terreno."
    if noticias_recientes >= 1 and reportes_agrupados >= 3:
        return "ROJA", f"Señal confirmada: {noticias_recientes} noticia(s) reciente(s) + {reportes_agrupados} reportes agrupados."
    if noticias_recientes >= 1:
        return "AMARILLA", f"1 señal: {noticias_recientes} noticia(s) reciente(s) en lugar crítico."
    if reportes_agrupados >= 3:
        return "AMARILLA", f"1 señal: {reportes_agrupados} alumnos distintos, mismo incidente agrupado."
    return "VERDE", "Sin señales recientes en lugares críticos (ventana 3 h)."


def evaluar_pilar3(noticias_recientes, medios_distintos, reportes_agrupados, confirmacion_ops, edad_fuente_min):
    """Función pura: regla decidida del Pilar 3 (accidentes). Retorna (nivel, motivo)."""
    if edad_fuente_min is None or edad_fuente_min > 60:
        return "SIN_DATOS", "Fuente de noticias sin responder hace más de 60 min: no se afirma Verde."
    if confirmacion_ops:
        return "ROJA", "Operaciones confirmó pista cortada / congestión extrema."
    if medios_distintos >= 2:
        return "ROJA", f"Señal confirmada: {medios_distintos} medios distintos publicaron el mismo accidente."
    if noticias_recientes >= 1 and reportes_agrupados >= 3:
        return "ROJA", f"Señal confirmada: noticia reciente + {reportes_agrupados} reportes agrupados."
    if noticias_recientes >= 1:
        return "AMARILLA", f"1 señal: {noticias_recientes} noticia(s) reciente(s) de accidente en eje crítico."
    if reportes_agrupados >= 3:
        return "AMARILLA", f"1 señal: {reportes_agrupados} alumnos distintos, mismo accidente agrupado."
    return "VERDE", "Sin accidentes recientes en ejes críticos (ventana 3 h)."


def evaluar_pilar4(senapred_nivel, gdacs_relevantes, corte_confirmado, edad_fuente_min):
    """Función pura: regla decidida del Pilar 4 (autoridad oficial). Retorna (nivel, motivo)."""
    if edad_fuente_min is None or edad_fuente_min > 120:
        return "SIN_DATOS", "Fuente oficial sin responder hace más de 120 min: no se afirma Verde."
    if senapred_nivel == "ROJA":
        return "ROJA", "SENAPRED Alerta Roja comunal vigente: Roja directa, sin corroborar (criterio U2)."
    if senapred_nivel == "AMARILLA":
        return "AMARILLA", "SENAPRED Alerta Amarilla comunal vigente."
    if gdacs_relevantes >= 1:
        return "AMARILLA", f"GDACS Orange/Red en Chile con {gdacs_relevantes} evento(s) vigente(s) relevante(s)."
    if corte_confirmado:
        return "AMARILLA", "Corte masivo Enel/SMAPA confirmado en el sector de la sede."
    return "VERDE", "Sin alerta oficial vigente relevante (SENAPRED sin Amarilla/Roja; GDACS sin evento Chile vigente)."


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


def evaluar_pilar2_y_guardar(conn):
    """Evalúa el Pilar 2 con noticias recientes ya persistidas. Reportes (Pilar 5) aún no conectados."""
    with conn.cursor() as db:
        db.execute(SCHEMA)
        db.execute(
            """
            SELECT
              COUNT(*) FILTER (WHERE publicado_at >= now() - interval '2 hours' AND consulta = ANY(%s) AND match_lugar AND match_evento),
              EXTRACT(EPOCH FROM (now() - MAX(captured_at))) / 60.0
            FROM noticias
            """,
            (CONSULTAS_PROTESTA,),
        )
        noticias_recientes, edad_fuente = db.fetchone()
        reportes_agrupados = 0  # Pilar 5 (app Android) aún no conectado al motor
        confirmacion_ops = False
        nivel, motivo = evaluar_pilar2(
            int(noticias_recientes or 0), reportes_agrupados, confirmacion_ops,
            float(edad_fuente) if edad_fuente is not None else None,
        )
        db.execute(
            "INSERT INTO evaluaciones_pilar2 (noticias_recientes, reportes_agrupados, confirmacion_ops, nivel, motivo) VALUES (%s,%s,%s,%s,%s)",
            (int(noticias_recientes or 0), reportes_agrupados, confirmacion_ops, nivel, motivo),
        )
    conn.commit()
    print(f"SEMAFORO P2 {nivel} | noticias_recientes={int(noticias_recientes or 0)} | reportes={reportes_agrupados} | ops={confirmacion_ops}", flush=True)
    return nivel, motivo


def evaluar_pilar3_y_guardar(conn):
    """Evalúa el Pilar 3 con noticias de accidentes recientes ya persistidas. Reportes (Pilar 5) aún no conectados."""
    with conn.cursor() as db:
        db.execute(SCHEMA)
        db.execute(
            """
            SELECT
              COUNT(*) FILTER (WHERE publicado_at >= now() - interval '2 hours' AND consulta = ANY(%s) AND match_lugar AND match_evento),
              COUNT(DISTINCT fuente) FILTER (WHERE publicado_at >= now() - interval '2 hours' AND consulta = ANY(%s) AND match_lugar AND match_evento),
              EXTRACT(EPOCH FROM (now() - MAX(captured_at))) / 60.0
            FROM noticias
            """,
            (CONSULTAS_ACCIDENTE, CONSULTAS_ACCIDENTE),
        )
        noticias_recientes, medios_distintos, edad_fuente = db.fetchone()
        reportes_agrupados = 0  # Pilar 5 (app Android) aún no conectado al motor
        confirmacion_ops = False
        nivel, motivo = evaluar_pilar3(
            int(noticias_recientes or 0), int(medios_distintos or 0),
            reportes_agrupados, confirmacion_ops,
            float(edad_fuente) if edad_fuente is not None else None,
        )
        db.execute(
            "INSERT INTO evaluaciones_pilar3 (noticias_recientes, medios_distintos, reportes_agrupados, confirmacion_ops, nivel, motivo) VALUES (%s,%s,%s,%s,%s,%s)",
            (int(noticias_recientes or 0), int(medios_distintos or 0), reportes_agrupados, confirmacion_ops, nivel, motivo),
        )
    conn.commit()
    print(f"SEMAFORO P3 {nivel} | noticias_recientes={int(noticias_recientes or 0)} | medios={int(medios_distintos or 0)} | reportes={reportes_agrupados} | ops={confirmacion_ops}", flush=True)
    return nivel, motivo


def evaluar_pilar4_y_guardar(conn):
    """Evalúa el Pilar 4 desde `alertas_oficiales` (capturador horario GDACS/SENAPRED)."""
    with conn.cursor() as db:
        db.execute(SCHEMA)
        # SENAPRED: manda la fila más reciente (automática o manual SENAPRED_MANUAL de Operaciones).
        db.execute(
            """
            SELECT nivel_origen FROM alertas_oficiales
            WHERE fuente IN ('SENAPRED','SENAPRED_MANUAL')
            ORDER BY captured_at DESC, id DESC LIMIT 1
            """
        )
        fila = db.fetchone()
        senapred_nivel = fila[0] if fila and fila[0] in ("AMARILLA", "ROJA") else None
        db.execute(
            """
            SELECT
              COUNT(*) FILTER (WHERE relevante_vigente AND captured_at >= now() - interval '130 minutes'),
              EXTRACT(EPOCH FROM (now() - MAX(captured_at))) / 60.0
            FROM alertas_oficiales WHERE fuente IN ('GDACS','GDACS_PING')
            """
        )
        gdacs_relevantes, edad_fuente = db.fetchone()
        corte_confirmado = False  # Enel/SMAPA sin feed: confirmación manual de Operaciones, aún no conectada
        nivel, motivo = evaluar_pilar4(
            senapred_nivel, int(gdacs_relevantes or 0), corte_confirmado,
            float(edad_fuente) if edad_fuente is not None else None,
        )
        db.execute(
            "INSERT INTO evaluaciones_pilar4 (senapred_nivel, gdacs_relevantes, corte_confirmado, edad_fuente_min, nivel, motivo) VALUES (%s,%s,%s,%s,%s,%s)",
            (senapred_nivel, int(gdacs_relevantes or 0), corte_confirmado,
             float(edad_fuente) if edad_fuente is not None else None, nivel, motivo),
        )
    conn.commit()
    print(f"SEMAFORO P4 {nivel} | senapred={senapred_nivel} | gdacs_relevantes={int(gdacs_relevantes or 0)} | corte={corte_confirmado}", flush=True)
    return nivel, motivo


def main():
    while True:
        try:
            with conectar() as conn:
                capturar(conn)
                evaluar_y_guardar(conn)
                evaluar_pilar2_y_guardar(conn)
                evaluar_pilar3_y_guardar(conn)
                evaluar_pilar4_y_guardar(conn)
        except Exception as exc:  # nunca morir: reintenta al próximo ciclo
            print(f"ERROR captura/evaluación: {exc}", flush=True)
        time.sleep(INTERVALO_SEG)


if __name__ == "__main__":
    main()
