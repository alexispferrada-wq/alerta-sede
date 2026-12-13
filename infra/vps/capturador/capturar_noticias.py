#!/usr/bin/env python3
"""
ALERTA SEDE (TIHV43 — Unidad 3) · MS-02 Ingesta — capturador de noticias (Pilar 2).

Cada 15 minutos consulta Google News RSS con consultas por lugar crítico de
Sede Maipú (Pajaritos, Metro Bueras, Plaza Maipú) y guarda cada noticia en
PostgreSQL (`noticias`), con el payload crudo en JSONB y marcas de coincidencia
(lugar / evento) calculadas sobre el titular.

La fuente es una **señal**, no un sensor: el motor evalúa el Pilar 2 usando
solo noticias recientes (≤2 h) con lugar + evento, corroboradas luego con
reportes de alumnos (Pilar 5) y confirmación de Operaciones.
Credenciales solo por variables de entorno. Sin secretos en código.
"""
import json
import os
import time
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import psycopg
from psycopg.types.json import Jsonb

INTERVALO_SEG = 900  # 15 minutos

# Pilar 2 (protestas) + Pilar 3 (accidentes). La columna `consulta` distingue el origen.
CONSULTAS = [
    "protesta Maipú",
    "manifestación Maipú",
    "corte Av. Pajaritos",
    "Metro Santiago Bueras cierre",
    "accidente Vespucio Sur",
    "choque Pajaritos Maipú",
    "colisión Camino a Melipilla",
    "accidente Maipú tránsito",
]

# Marcado sin acentos: se normaliza el titular antes de comparar.
LUGARES = ["pajaritos", "santiago bueras", "metro bueras", "plaza de maipu", "plaza maipu", "maipu"]
EVENTOS = [
    "protesta", "manifestacion", "corte", "bloqueo", "desvio", "cierre", "interrupcion", "evacuacion",
    "accidente", "choque", "colision", "pista cortada",
]

SCHEMA = """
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
-- Latido de la fuente: se actualiza en cada ciclo exitoso aunque no haya
-- articulos nuevos. Sin esto, una hora sin novedades se confunde con caida.
CREATE TABLE IF NOT EXISTS fuentes_estado (
    nombre      TEXT PRIMARY KEY,
    ultima_ok   TIMESTAMPTZ NOT NULL DEFAULT now(),
    detalle     TEXT
);
"""


def normalizar(texto):
    nfkd = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def conectar():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ.get("PGPORT", "5432"),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
        connect_timeout=10,
    )


def fetch_rss(consulta):
    qs = urllib.parse.urlencode({"q": consulta, "hl": "es-CL", "gl": "CL", "ceid": "CL:es-419"})
    url = f"https://news.google.com/rss/search?{qs}"
    req = urllib.request.Request(url, headers={"User-Agent": "AlertaSede-Capturador/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return ET.fromstring(r.read())


def ciclo(conn):
    with conn.cursor() as db:
        db.execute(SCHEMA)
    conn.commit()
    total_nuevas = 0
    consultas_ok = 0
    for consulta in CONSULTAS:
        try:
            root = fetch_rss(consulta)
            consultas_ok += 1
        except Exception as exc:
            print(f"ERROR RSS {consulta}: {exc}", flush=True)
            continue
        nuevas = 0
        for item in root.findall(".//item"):
            titulo = (item.findtext("title") or "").strip()
            enlace = (item.findtext("link") or "").strip()
            if not titulo or not enlace:
                continue
            try:
                publicado = parsedate_to_datetime(item.findtext("pubDate") or "")
                if publicado is not None and publicado.tzinfo is None:
                    publicado = publicado.replace(tzinfo=timezone.utc)
            except Exception:
                publicado = None
            titulo_norm = normalizar(titulo)
            match_lugar = any(k in titulo_norm for k in LUGARES)
            match_evento = any(k in titulo_norm for k in EVENTOS)
            raw = {
                "title": titulo,
                "link": enlace,
                "pubDate": item.findtext("pubDate"),
                "description": item.findtext("description"),
                "source": item.findtext("source"),
            }
            with conn.cursor() as db:
                cur = db.execute(
                    """
                    INSERT INTO noticias (titulo, enlace, fuente, publicado_at, consulta, match_lugar, match_evento, raw_json)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                    ON CONFLICT (enlace) DO NOTHING
                    """,
                    (
                        titulo,
                        enlace,
                        item.findtext("source"),
                        publicado,
                        consulta,
                        match_lugar,
                        match_evento,
                        Jsonb(raw),
                    ),
                )
                nuevas += cur.rowcount
        conn.commit()
        total_nuevas += nuevas
        print(f"RSS '{consulta}': {nuevas} nuevas", flush=True)
    # Latido: la fuente respondio (aunque haya 0 novedades). Esto evita el
    # falso SIN_DATOS por falta de noticias nuevas en la ultima hora.
    if consultas_ok:
        with conn.cursor() as db:
            db.execute(
                """
                INSERT INTO fuentes_estado (nombre, ultima_ok, detalle) VALUES ('noticias_rss', now(), %s)
                ON CONFLICT (nombre) DO UPDATE SET ultima_ok=now(), detalle=EXCLUDED.detalle
                """,
                (f"ciclo_ok: {consultas_ok}/{len(CONSULTAS)} consultas, {total_nuevas} nuevas",),
            )
        conn.commit()
    print(f"OK ciclo noticias: {total_nuevas} nuevas en total", flush=True)
    return total_nuevas


def main():
    while True:
        try:
            with conectar() as conn:
                ciclo(conn)
        except Exception as exc:  # nunca morir: reintenta al próximo ciclo
            print(f"ERROR ciclo noticias: {exc}", flush=True)
        time.sleep(INTERVALO_SEG)


if __name__ == "__main__":
    main()
