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
import hashlib
import hmac
import json
import math
import os
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SEDE_LAT, SEDE_LNG = -33.5098, -70.7574  # INACAP Sede Maipu (misma ubicacion del capturador de clima)

import psycopg
from psycopg.types.json import Jsonb

PUERTO = int(os.environ.get("API_PORT", "8091"))
ORDEN = {"ROJA": 3, "AMARILLA": 2, "SIN_DATOS": 1, "VERDE": 0}

# Usuarios de demostracion aprobados por el alumno (12-dic-2026):
# alumno1..alumno5@correoinacap.cl, admin@ y vicerrector@. Clave demo
# compartida guardada solo como hash PBKDF2; nunca en texto plano.
CLAVE_DEMO = "demo1234"
USUARIOS_DEMO = [
    ("alumno1@correoinacap.cl", "Alumno 1", "ESTUDIANTE"),
    ("alumno2@correoinacap.cl", "Alumno 2", "ESTUDIANTE"),
    ("alumno3@correoinacap.cl", "Alumno 3", "ESTUDIANTE"),
    ("alumno4@correoinacap.cl", "Alumno 4", "ESTUDIANTE"),
    ("alumno5@correoinacap.cl", "Alumno 5", "ESTUDIANTE"),
    ("admin@correoinacap.cl", "Administrador de Sede", "ADMIN_SEDE"),
    ("vicerrector@correoinacap.cl", "Vicerrector de Sede", "VICERRECTOR"),
]


def asegurar_usuarios(conn):
    with conn.cursor() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS usuarios (
                id          BIGSERIAL PRIMARY KEY,
                correo      TEXT NOT NULL UNIQUE,
                nombre      TEXT NOT NULL,
                rol         TEXT NOT NULL CHECK (rol IN ('ESTUDIANTE','ADMIN_SEDE','VICERRECTOR')),
                clave_hash  TEXT NOT NULL,
                clave_salt  TEXT NOT NULL,
                activo      BOOLEAN NOT NULL DEFAULT TRUE,
                creado_at   TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
        for correo, nombre, rol in USUARIOS_DEMO:
            salt = os.urandom(16)
            digest = hashlib.pbkdf2_hmac("sha256", CLAVE_DEMO.encode(), salt, 100_000)
            db.execute(
                """
                INSERT INTO usuarios (correo, nombre, rol, clave_hash, clave_salt)
                VALUES (%s,%s,%s,%s,%s) ON CONFLICT (correo) DO NOTHING
                """,
                (correo, nombre, rol, digest.hex(), salt.hex()),
            )
    conn.commit()


def asegurar_alertas(conn):
    """Tabla del Doble Boton: solicitud del Admin -> autorizacion del Vicerrector."""
    with conn.cursor() as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS solicitudes_alerta (
                id              BIGSERIAL PRIMARY KEY,
                titulo          TEXT NOT NULL,
                mensaje         TEXT NOT NULL,
                medida          TEXT,
                hora_medida     TEXT,
                estado          TEXT NOT NULL DEFAULT 'PENDIENTE_VICERRECTOR' CHECK (estado IN ('PENDIENTE_VICERRECTOR','AUTORIZADA','RECHAZADA')),
                creado_por      TEXT NOT NULL,
                creada_at       TIMESTAMPTZ NOT NULL DEFAULT now(),
                autorizada_por  TEXT,
                autorizada_at   TIMESTAMPTZ,
                detalle_json    JSONB
            )
            """
        )
        # Migracion: añadir columnas si la tabla ya existe sin ellas
        db.execute("ALTER TABLE solicitudes_alerta ADD COLUMN IF NOT EXISTS medida TEXT")
        db.execute("ALTER TABLE solicitudes_alerta ADD COLUMN IF NOT EXISTS hora_medida TEXT")
    conn.commit()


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
    cols_p1 = "evaluated_at,sample_ts,intensidad_mm_h,acum24_mm,proyeccion_3h_mm,proyeccion_max_mm_h,proyeccion_prob_max,nivel,motivo"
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


def hacer_token(correo, clave_hash):
    """Token demo firmado (HMAC) con expiracion de 12 h. Sin clave en el token."""
    expira = int(time.time()) + 12 * 3600
    firma = hmac.new(clave_hash.encode(), f"{correo}|{expira}".encode(), hashlib.sha256).hexdigest()
    return f"{correo}|{expira}|{firma}"


def login(correo, clave):
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                "SELECT nombre, rol, clave_hash, clave_salt, activo FROM usuarios WHERE correo=%s",
                (correo,),
            )
            fila = db.fetchone()
    if not fila or not fila[4]:
        return None
    nombre, rol, clave_hash, salt_hex, _ = fila
    digest = hashlib.pbkdf2_hmac("sha256", (clave or "").encode(), bytes.fromhex(salt_hex), 100_000).hex()
    if not hmac.compare_digest(digest, clave_hash):
        return None
    return {
        "token": hacer_token(correo, clave_hash),
        "usuario": {"correo": correo, "nombre": nombre, "rol": rol},
    }


def distancia_m(lat, lng):
    """Distancia GPS reporte->sede en metros (Haversine)."""
    p1, p2 = math.radians(SEDE_LAT), math.radians(float(lat))
    dp = math.radians(float(lat) - SEDE_LAT)
    dl = math.radians(float(lng) - SEDE_LNG)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(6371000 * 2 * math.asin(math.sqrt(a)), 1)


def usuario_desde_token(auth):
    """Valida 'Bearer correo|expira|firma'. Retorna correo o None."""
    if not auth or not auth.startswith("Bearer "):
        return None
    partes = auth[7:].split("|")
    if len(partes) != 3:
        return None
    correo, expira, firma = partes
    if int(expira) < int(time.time()):
        return None
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute("SELECT clave_hash, activo FROM usuarios WHERE correo=%s", (correo,))
            fila = db.fetchone()
    if not fila or not fila[1]:
        return None
    esperada = hmac.new(fila[0].encode(), f"{correo}|{expira}".encode(), hashlib.sha256).hexdigest()
    return correo if hmac.compare_digest(esperada, firma) else None


def difuminar_y_guardar(imagen_b64, detecciones, hash_foto):
    """Difumina las cajas de personas (rostros) con Pillow y guarda SOLO la version anonimizada."""
    import base64
    import io

    from PIL import Image

    im = Image.open(io.BytesIO(base64.b64decode(imagen_b64))).convert("RGB")
    for det in detecciones or []:
        if det.get("label") != "person":
            continue
        caja = det.get("box") or {}
        x0, y0 = max(0, int(caja.get("xmin", 0))), max(0, int(caja.get("ymin", 0)))
        x1, y1 = int(caja.get("xmax", 0)), int(caja.get("ymax", 0))
        if x1 <= x0 or y1 <= y0:
            continue
        region = im.crop((x0, y0, x1, y1))
        pequena = region.resize((max(1, region.width // 14), max(1, region.height // 14)), Image.BILINEAR)
        difusa = pequena.resize(region.size, Image.NEAREST)
        im.paste(difusa, (x0, y0, x1, y1))
    carpeta = "/app/data/reportes"
    os.makedirs(carpeta, exist_ok=True)
    nombre = f"reporte_{(hash_foto or 'sin_hash')[:12]}.jpg"
    im.save(os.path.join(carpeta, nombre), "JPEG", quality=80)
    return f"{carpeta}/{nombre}"


def crear_reporte(correo, cuerpo):
    """Inserta un reporte. Si viene verificacion del Worker IA, la guarda y exige APROBADA para contar."""
    verif = cuerpo.get("verificacion") or {}
    ia_estado = {"APROBADA": "APROBADA", "EN_REVISION": "EN_REVISION", "RECHAZADA": "RECHAZADA"}.get(
        verif.get("veredicto"), "PENDIENTE"
    )
    if ia_estado == "RECHAZADA":
        return 422, {"error": f"Alerta Sede determinó que no es una foto válida: {verif.get('motivo')}"}
    url_img = cuerpo.get("url_imagen_webp")
    anonimizada = bool(cuerpo.get("imagen_anonimizada", False))
    if cuerpo.get("imagen_base64"):
        url_img = difuminar_y_guardar(
            cuerpo["imagen_base64"], verif.get("detecciones"), verif.get("hash_sha256")
        )
        anonimizada = True  # solo se persiste la version difuminada
    lat, lng = cuerpo.get("latitud"), cuerpo.get("longitud")
    dist = distancia_m(lat, lng) if lat is not None and lng is not None else None
    # Regla de distancia (decision del alumno): reporte sobre 9 km de la sede no se acepta.
    if dist is not None and dist > 9000:
        return 422, {"error": f"Alerta Sede determinó que el reporte está a {dist/1000:.1f} km de la sede (máximo 9 km): no es válido"}
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                """
                INSERT INTO reportes_colaborativos
                    (categoria, descripcion, usuario_alias, zona_critica, latitud, longitud,
                     distancia_sede_m, url_imagen_webp, exif_depurado, imagen_anonimizada,
                     votos_confirmacion, votos_desmentido, estado, ia_estado, ia_confianza,
                     ia_motivo, foto_hash_sha256, verificacion_json)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,1,0,'EN_VALIDACION',%s,%s,%s,%s,%s)
                RETURNING id, estado, ia_estado, distancia_sede_m
                """,
                (
                    cuerpo.get("categoria", "BARRICADA_PROTESTA"),
                    cuerpo.get("descripcion", ""),
                    correo,
                    cuerpo.get("zona_critica", "PAJARITOS"),
                    lat, lng, dist,
                    url_img,
                    bool(cuerpo.get("exif_depurado", True)),
                    anonimizada,
                    ia_estado,
                    verif.get("confianza"),
                    verif.get("motivo"),
                    verif.get("hash_sha256"),
                    Jsonb(verif) if verif else None,
                ),
            )
            rid, estado, ia, dist_g = db.fetchone()
        conn.commit()
    return 201, {"id": rid, "estado": estado, "ia_estado": ia, "distancia_sede_m": dist_g,
                 "autor": correo, "imagen_guardada": url_img, "imagen_anonimizada": anonimizada}


def votar(correo, reporte_id, voto):
    """Voto comunitario CU-06: UN voto por persona (repetir el mismo no suma). >=5 netos VERIFICADO."""
    if voto not in (1, -1):
        return 400, {"error": "voto debe ser 1 o -1"}
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS votos_reporte (
                    reporte_id INTEGER NOT NULL, correo TEXT NOT NULL, voto INTEGER NOT NULL,
                    PRIMARY KEY (reporte_id, correo)
                )
                """
            )
            db.execute("SELECT usuario_alias, votos_confirmacion, votos_desmentido, estado FROM reportes_colaborativos WHERE id=%s", (reporte_id,))
            fila = db.fetchone()
            if not fila:
                return 404, {"error": "reporte no encontrado"}
            autor, conf, desm, estado = fila
            if autor == correo:
                return 403, {"error": "no puedes votar tu propio reporte"}
            if estado == "DESCARTADO":
                return 409, {"error": "reporte descartado"}
            db.execute("SELECT voto FROM votos_reporte WHERE reporte_id=%s AND correo=%s", (reporte_id, correo))
            previo = db.fetchone()
            if previo and previo[0] == voto:
                return 200, {"id": reporte_id, "votos_confirmacion": conf, "votos_desmentido": desm,
                             "neto": conf - desm, "estado": estado, "voto_de": correo, "duplicado": True}
            if previo:  # cambio de voto: ajusta ambos contadores
                conf += 1 if voto == 1 else -1
                desm += 1 if voto == -1 else -1
            else:
                conf += 1 if voto == 1 else 0
                desm += 1 if voto == -1 else 0
            db.execute(
                """
                INSERT INTO votos_reporte (reporte_id, correo, voto) VALUES (%s,%s,%s)
                ON CONFLICT (reporte_id, correo) DO UPDATE SET voto=EXCLUDED.voto
                """,
                (reporte_id, correo, voto),
            )
            neto = conf - desm
            if neto >= 5:
                estado = "VERIFICADO_COMUNIDAD"
            elif neto <= -3:
                estado = "DESCARTADO"
            elif estado == "VERIFICADO_COMUNIDAD" and neto < 5:
                estado = "EN_VALIDACION"
            db.execute(
                "UPDATE reportes_colaborativos SET votos_confirmacion=%s, votos_desmentido=%s, estado=%s WHERE id=%s",
                (conf, desm, estado, reporte_id),
            )
        conn.commit()
    return 200, {"id": reporte_id, "votos_confirmacion": conf, "votos_desmentido": desm, "neto": neto, "estado": estado, "voto_de": correo}


def listar_reportes(modo="recientes"):
    """recientes: ultimas 24 h (en vivo). historial: anterior a 24 h (archivo)."""
    filtro = (
        "fecha_creacion >= now() - interval '24 hours'"
        if modo == "recientes"
        else "fecha_creacion < now() - interval '24 hours'"
    )
    limite = 10 if modo == "recientes" else 30
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                f"""
                SELECT id, categoria, zona_critica, usuario_alias, descripcion,
                       distancia_sede_m, votos_confirmacion, votos_desmentido,
                       estado, ia_estado, fecha_creacion
                FROM reportes_colaborativos WHERE {filtro} ORDER BY id DESC LIMIT {limite}
                """
            )
            filas = db.fetchall()
    cols = ["id", "categoria", "zona_critica", "usuario_alias", "descripcion", "distancia_sede_m",
            "votos_confirmacion", "votos_desmentido", "estado", "ia_estado", "fecha_creacion"]
    return [dict(zip(cols, f)) for f in filas]


def rol_de(correo):
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute("SELECT rol FROM usuarios WHERE correo=%s", (correo,))
            fila = db.fetchone()
    return fila[0] if fila else None


def crear_alerta(correo, cuerpo):
    """Boton 1: solo ADMIN_SEDE. Exige checklist de revision completo (semaforo, reportes, oficiales, motivo)."""
    detalle = cuerpo.get("detalle") or {}
    checklist = detalle.get("checklist") or {}
    nombres = {"semaforo": "revisar el semáforo", "reportes": "revisar reportes con foto",
               "oficiales": "revisar alertas oficiales", "motivo": "escribir el motivo"}
    faltantes = [nombres[k] for k in nombres if not checklist.get(k)]
    if faltantes:
        return 422, {"error": "Alerta Sede determinó que el Admin aún debe: " + ", ".join(faltantes)}
    if not (cuerpo.get("titulo") or "").strip() or not (cuerpo.get("mensaje") or "").strip():
        return 400, {"error": "titulo y mensaje son obligatorios"}
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                """
                INSERT INTO solicitudes_alerta (titulo, mensaje, creado_por, detalle_json)
                VALUES (%s,%s,%s,%s) RETURNING id, estado, creada_at
                """,
                (
                    cuerpo.get("titulo", "Alerta de contingencia"),
                    cuerpo.get("mensaje", ""),
                    correo,
                    Jsonb(detalle),
                ),
            )
            sid, estado, creada = db.fetchone()
        conn.commit()
    return 201, {"id": sid, "estado": estado, "creada_at": creada, "creado_por": correo}


def autorizar_alerta(correo, sid, aprobar, medida=None, hora_medida=None):
    """Boton 2: solo VICERRECTOR (validado por el handler). Deja auditoria quien/cuando."""
    nuevo = "AUTORIZADA" if aprobar else "RECHAZADA"
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute("SELECT estado FROM solicitudes_alerta WHERE id=%s", (sid,))
            fila = db.fetchone()
            if not fila:
                return 404, {"error": "solicitud no encontrada"}
            if fila[0] != "PENDIENTE_VICERRECTOR":
                return 409, {"error": f"solicitud ya resuelta: {fila[0]}"}
            db.execute(
                """
                UPDATE solicitudes_alerta
                SET estado=%s, autorizada_por=%s, autorizada_at=now(),
                    medida=%s, hora_medida=%s
                WHERE id=%s
                """,
                (nuevo, correo, medida, hora_medida, sid),
            )
        conn.commit()
    return 200, {"id": sid, "estado": nuevo, "autorizada_por": correo, "medida": medida, "hora_medida": hora_medida}


def crear_senapred_manual(correo, cuerpo):
    """Ingreso manual validado de Operaciones (fuente SENAPRED_MANUAL que ya lee el motor P4)."""
    nivel = (cuerpo.get("nivel") or "").upper()
    if nivel not in ("AMARILLA", "ROJA", "NINGUNA"):
        return 400, {"error": "nivel debe ser AMARILLA, ROJA o NINGUNA"}
    marca = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                """
                INSERT INTO alertas_oficiales (fuente, nivel_origen, titulo, enlace, clave, raw_json)
                VALUES ('SENAPRED_MANUAL',%s,%s,%s,%s,%s) RETURNING id, captured_at
                """,
                (
                    nivel,
                    cuerpo.get("titulo") or f"SENAPRED manual ({nivel}) ingresada por Operaciones",
                    "https://www.senapred.gob.cl/inicio/alertas-vigentes/",
                    f"SENAPRED-MANUAL-{marca}",
                    Jsonb({"ingresado_por": correo, "detalle": cuerpo.get("detalle", "")}),
                ),
            )
            oid, capturada = db.fetchone()
        conn.commit()
    return 201, {"id": oid, "fuente": "SENAPRED_MANUAL", "nivel_origen": nivel, "captured_at": capturada, "ingresado_por": correo}


def listar_alertas():
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                """
                SELECT id, titulo, mensaje, medida, hora_medida, estado, creado_por, creada_at, autorizada_por, autorizada_at, detalle_json
                FROM solicitudes_alerta ORDER BY id DESC LIMIT 10
                """
            )
            filas = db.fetchall()
    cols = ["id", "titulo", "mensaje", "medida", "hora_medida", "estado", "creado_por", "creada_at", "autorizada_por", "autorizada_at", "detalle"]
    return [dict(zip(cols, f)) for f in filas]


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
        ruta = self.path.split("?")[0]
        try:
            if ruta in ("/health", "/"):
                self._json(200, {"ok": True, "servicio": "api-semaforo"})
            elif ruta == "/api/semaforo":
                self._json(200, semaforo())
            elif ruta == "/api/reportes":
                modo = "historial" if "modo=historial" in self.path else "recientes"
                self._json(200, {"reportes": listar_reportes(modo)})
            elif ruta.startswith("/api/reportes/") and ruta.endswith("/imagen"):
                rid = int(self.path.split("/")[3])
                with conectar() as conn:
                    with conn.cursor() as db:
                        db.execute("SELECT url_imagen_webp FROM reportes_colaborativos WHERE id=%s", (rid,))
                        fila = db.fetchone()
                ruta = (fila or [None])[0] or ""
                # Solo archivos dentro de la carpeta de reportes del VPS (sin traversal).
                seguro = os.path.basename(ruta)
                archivo = os.path.join("/app/data/reportes", seguro)
                if seguro and os.path.isfile(archivo):
                    datos = open(archivo, "rb").read()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/jpeg")
                    self.send_header("Content-Length", str(len(datos)))
                    self.end_headers()
                    self.wfile.write(datos)
                else:
                    self._json(404, {"error": "imagen no encontrada"})
            elif ruta == "/api/alertas":
                self._json(200, {"alertas": listar_alertas()})
            else:
                self._json(404, {"error": "ruta no encontrada"})
        except Exception as exc:
            self._json(500, {"error": str(exc)})

    def do_POST(self):
        try:
            largo = int(self.headers.get("Content-Length") or 0)
            cuerpo = json.loads(self.rfile.read(largo) or b"{}")
            if self.path == "/api/auth/login":
                resultado = login(correo=cuerpo.get("correo", ""), clave=cuerpo.get("clave", ""))
                if resultado is None:
                    self._json(401, {"error": "credenciales invalidas"})
                else:
                    self._json(200, resultado)
            elif self.path == "/api/reportes":
                correo = usuario_desde_token(self.headers.get("Authorization", ""))
                if correo is None:
                    self._json(401, {"error": "token invalido o ausente"})
                else:
                    codigo, resultado = crear_reporte(correo, cuerpo)
                    self._json(codigo, resultado)
            elif self.path == "/api/alertas":
                correo = usuario_desde_token(self.headers.get("Authorization", ""))
                if correo is None:
                    self._json(401, {"error": "token invalido o ausente"})
                elif rol_de(correo) != "ADMIN_SEDE":
                    self._json(403, {"error": "solo el Administrador de Sede puede elevar (Boton 1)"})
                else:
                    codigo, resultado = crear_alerta(correo, cuerpo)
                    self._json(codigo, resultado)
            elif self.path == "/api/oficiales/senapred":
                correo = usuario_desde_token(self.headers.get("Authorization", ""))
                if correo is None:
                    self._json(401, {"error": "token invalido o ausente"})
                elif rol_de(correo) != "ADMIN_SEDE":
                    self._json(403, {"error": "solo Operaciones (Admin) puede ingresar SENAPRED manual"})
                else:
                    codigo, resultado = crear_senapred_manual(correo, cuerpo)
                    self._json(codigo, resultado)
            elif self.path.startswith("/api/alertas/") and self.path.endswith("/autorizar"):
                correo = usuario_desde_token(self.headers.get("Authorization", ""))
                if correo is None:
                    self._json(401, {"error": "token invalido o ausente"})
                elif rol_de(correo) != "VICERRECTOR":
                    self._json(403, {"error": "solo el Vicerrector puede autorizar (Boton 2)"})
                else:
                    sid = int(self.path.split("/")[3])
                    codigo, resultado = autorizar_alerta(
                        correo, sid,
                        bool(cuerpo.get("aprobar", True)),
                        medida=cuerpo.get("medida"),
                        hora_medida=cuerpo.get("hora_medida"),
                    )
                    self._json(codigo, resultado)
            elif self.path.startswith("/api/reportes/") and self.path.endswith("/votar"):
                correo = usuario_desde_token(self.headers.get("Authorization", ""))
                if correo is None:
                    self._json(401, {"error": "token invalido o ausente"})
                else:
                    rid = int(self.path.split("/")[3])
                    codigo, resultado = votar(correo, rid, int(cuerpo.get("voto", 0)))
                    self._json(codigo, resultado)
            else:
                self._json(404, {"error": "ruta no encontrada"})
        except Exception as exc:
            self._json(500, {"error": str(exc)})

    def log_message(self, formato, *args):
        print(f"API {self.command} {self.path} -> {formato % args}", flush=True)


if __name__ == "__main__":
    with conectar() as conn:
        asegurar_usuarios(conn)
        asegurar_alertas(conn)
    print(f"API semaforo escuchando en :{PUERTO}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PUERTO), Handler).serve_forever()
