#!/usr/bin/env python3
"""
ALERTA SEDE (TIHV43 — Unidad 3) · API de solo lectura del semáforo (MS-02).

Expone la última evaluación de cada pilar guardada por el motor en el VPS:
  GET /health        -> {"ok": true}
  GET /api/semaforo  -> nivel global + detalle por pilar (P1..P5)
Solo lectura (GET). Se publica únicamente en 127.0.0.1 del host; la
exposición pública llegará vía el dominio con proxy inverso y autenticación.
Credenciales solo por variables de entorno. Sin secretos en código.
"""
import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg

PUERTO = int(os.environ.get("API_PORT", "8091"))
ORDEN = {"ROJA": 3, "AMARILLA": 2, "SIN_DATOS": 1, "VERDE": 0}


def conectar():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ.get("PGPORT", "5432"),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
        connect_timeout=10,
    )


def ultima(conn, tabla, columnas):
    with conn.cursor() as db:
        db.execute(f"SELECT {columnas} FROM {tabla} ORDER BY id DESC LIMIT 1")
        fila = db.fetchone()
    if not fila:
        return None
    return dict(zip(columnas.split(","), fila))


def jsonable(valor):
    if isinstance(valor, datetime):
        return valor.isoformat()
    return valor


def semaforo():
    cols_p1 = "evaluated_at,sample_ts,intensidad_mm_h,acum24_mm,nivel,motivo"
    cols_p2 = "evaluated_at,noticias_recientes,reportes_agrupados,confirmacion_ops,nivel,motivo"
    cols_p3 = "evaluated_at,noticias_recientes,medios_distintos,reportes_agrupados,confirmacion_ops,nivel,motivo"
    cols_p4 = "evaluated_at,senapred_nivel,gdacs_relevantes,corte_confirmado,edad_fuente_min,nivel,motivo"
    cols_p5 = "evaluated_at,verificados_vigentes,agrupados_max,edad_heartbeat_min,nivel,motivo"
    with conectar() as conn:
        pilares = {
            "pilar1_lluvia": ultima(conn, "evaluaciones_pilar1", cols_p1),
            "pilar2_protestas": ultima(conn, "evaluaciones_pilar2", cols_p2),
            "pilar3_accidentes": ultima(conn, "evaluaciones_pilar3", cols_p3),
            "pilar4_alertas_oficiales": ultima(conn, "evaluaciones_pilar4", cols_p4),
            "pilar5_reportes": ultima(conn, "evaluaciones_pilar5", cols_p5),
        }
    niveles = [p["nivel"] for p in pilares.values() if p]
    global_nivel = max(niveles, key=lambda n: ORDEN.get(n, 0)) if niveles else "SIN_DATOS"
    return {
        "sistema": "Alerta Sede",
        "generado_at": datetime.now(timezone.utc).isoformat(),
        "nivel_global": global_nivel,
        "resumen_niveles": {n: niveles.count(n) for n in ("VERDE", "AMARILLA", "ROJA", "SIN_DATOS")},
        "pilares": pilares,
    }


class Handler(BaseHTTPRequestHandler):
    def _json(self, codigo, cuerpo):
        data = json.dumps(cuerpo, default=jsonable, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        try:
            if self.path in ("/health", "/"):
                self._json(200, {"ok": True, "servicio": "api-semaforo"})
            elif self.path == "/api/semaforo":
                self._json(200, semaforo())
            else:
                self._json(404, {"error": "ruta no encontrada"})
        except Exception as exc:
            self._json(500, {"error": str(exc)})

    def do_POST(self):
        self._json(405, {"error": "API de solo lectura: use GET"})

    def log_message(self, formato, *args):
        print(f"API {self.command} {self.path} -> {formato % args}", flush=True)


if __name__ == "__main__":
    print(f"API semaforo escuchando en :{PUERTO}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PUERTO), Handler).serve_forever()
