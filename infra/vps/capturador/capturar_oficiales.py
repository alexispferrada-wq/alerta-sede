#!/usr/bin/env python3
"""
ALERTA SEDE (TIHV43 — Unidad 3) · MS-02 Ingesta — capturador oficial (Pilar 4).

Cada 60 minutos:
  1) GDACS RSS (sin clave): guarda cada evento en `alertas_oficiales` con su
     nivel (Green/Orange/Red), país/iso3 y vigencia. Marca
     `relevante_vigente=true` solo si es Chile (CHL) + Orange/Red + vigente:
     el resto se guarda como evidencia pero NO gatilla el semáforo.
  2) SENAPRED (timebox de scraping): intenta extraer "Alerta Roja/Amarilla"
     que mencione Maipú/RM desde la página pública. La extracción simple no
     es concluyente (el sitio responde el home): en ese caso guarda una fila
     heartbeat `sin_extraccion` como auditoría. El camino manual validado
     (fuente=SENAPRED_MANUAL, insertada por Operaciones) usa la misma tabla.
Credenciales solo por variables de entorno. Sin secretos en código.
"""
import html
import os
import re
import time
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import psycopg
from psycopg.types.json import Jsonb

INTERVALO_SEG = 3600  # 1 hora
GDACS_URL = "https://www.gdacs.org/xml/rss.xml"
SENAPRED_URL = "https://www.senapred.gob.cl/inicio/alertas-vigentes/"

SCHEMA = """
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


def parse_fecha(valor):
    try:
        dt = parsedate_to_datetime(valor or "")
        if dt is not None and dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except Exception:
        return None


def capturar_gdacs(conn):
    """Descarga el RSS de GDACS y upserta cada evento. Retorna nº de items."""
    req = urllib.request.Request(GDACS_URL, headers={"User-Agent": "AlertaSede-Capturador/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = root.findall(".//item")
    ahora = datetime.now(timezone.utc)
    with conn.cursor() as db:
        for item in items:
            d = {}
            for ch in item:
                d[ch.tag.split("}")[-1]] = (ch.text or "").strip()
            clave = d.get("guid") or d.get("link") or ""
            if not clave:
                continue
            nivel = d.get("alertlevel") or ""
            relevante = (
                d.get("iso3") == "CHL"
                and nivel in ("Orange", "Red")
                and (d.get("iscurrent") or "").lower() == "true"
            )
            db.execute(
                """
                INSERT INTO alertas_oficiales
                    (fuente, nivel_origen, titulo, enlace, clave, evento_tipo, pais, iso3,
                     publicado_at, vigente_hasta, relevante_vigente, raw_json)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT (clave) DO UPDATE SET
                    nivel_origen=EXCLUDED.nivel_origen, titulo=EXCLUDED.titulo,
                    pais=EXCLUDED.pais, iso3=EXCLUDED.iso3,
                    vigente_hasta=EXCLUDED.vigente_hasta,
                    relevante_vigente=EXCLUDED.relevante_vigente,
                    raw_json=EXCLUDED.raw_json, captured_at=now()
                """,
                (
                    "GDACS", nivel, d.get("title"), d.get("link"), clave,
                    d.get("eventtype"), d.get("country"), d.get("iso3"),
                    parse_fecha(d.get("pubDate")), parse_fecha(d.get("todate")),
                    relevante, Jsonb(d),
                ),
            )
        # Heartbeat: prueba de ciclo OK aunque ningún evento cambie.
        marca = ahora.strftime("%Y%m%dT%H%M")
        db.execute(
            """
            INSERT INTO alertas_oficiales (fuente, nivel_origen, titulo, enlace, clave, raw_json)
            VALUES ('GDACS_PING','OK','Ciclo GDACS OK',%s,%s,%s)
            ON CONFLICT (clave) DO NOTHING
            """,
            (GDACS_URL, f"GDACS-PING-{marca}", Jsonb({"items": len(items), "at": marca})),
        )
    conn.commit()
    print(f"OK GDACS: {len(items)} eventos en feed (ciclo horario)", flush=True)
    return len(items)


def intentar_senapred(conn):
    """Timebox SENAPRED: extrae Roja/Amarilla que mencione Maipú/RM; si no, heartbeat."""
    marca = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M")
    nivel, detalle = None, {}
    try:
        req = urllib.request.Request(SENAPRED_URL, headers={"User-Agent": "Mozilla/5.0 (AlertaSede-Capturador)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read().decode("utf-8", "ignore")
            url_final = r.geturl()
        texto = re.sub(r"<(script|style).*?</\1>", " ", body, flags=re.S | re.I)
        texto = normalizar(html.unescape(re.sub(r"<[^>]+>", " ", texto)))
        detalle = {"url_final": url_final, "bytes": len(body)}
        for patron, niv in [(r"alerta\s+roja", "ROJA"), (r"alerta\s+amarilla", "AMARILLA")]:
            m = re.search(patron, texto)
            if m:
                ventana = texto[max(0, m.start() - 200): m.start() + 300]
                if any(z in ventana for z in ("maipu", "metropolitana", "santiago")):
                    nivel, detalle["contexto"] = niv, ventana
                    break
    except Exception as exc:
        detalle = {"error": str(exc)}
    with conn.cursor() as db:
        if nivel:
            db.execute(
                """
                INSERT INTO alertas_oficiales (fuente, nivel_origen, titulo, enlace, clave, raw_json)
                VALUES ('SENAPRED',%s,'SENAPRED: alerta vigente detectada',%s,%s,%s)
                ON CONFLICT (clave) DO NOTHING
                """,
                (nivel, SENAPRED_URL, f"SENAPRED-{marca}", Jsonb(detalle)),
            )
            print(f"OK SENAPRED: alerta {nivel} detectada", flush=True)
        else:
            db.execute(
                """
                INSERT INTO alertas_oficiales (fuente, nivel_origen, titulo, enlace, clave, raw_json)
                VALUES ('SENAPRED','sin_extraccion','SENAPRED sin extracción concluyente (heartbeat)',%s,%s,%s)
                ON CONFLICT (clave) DO NOTHING
                """,
                (SENAPRED_URL, f"SENAPRED-{marca}", Jsonb(detalle)),
            )
            print("OK SENAPRED: sin extracción concluyente (heartbeat guardado)", flush=True)
    conn.commit()
    return nivel


def main():
    while True:
        try:
            with conectar() as conn:
                with conn.cursor() as db:
                    db.execute(SCHEMA)
                conn.commit()
                try:
                    capturar_gdacs(conn)
                except Exception as exc:
                    print(f"ERROR GDACS: {exc}", flush=True)
                try:
                    intentar_senapred(conn)
                except Exception as exc:
                    print(f"ERROR SENAPRED: {exc}", flush=True)
        except Exception as exc:  # nunca morir: reintenta al próximo ciclo
            print(f"ERROR ciclo oficiales: {exc}", flush=True)
        time.sleep(INTERVALO_SEG)


if __name__ == "__main__":
    main()
