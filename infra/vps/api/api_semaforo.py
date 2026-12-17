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
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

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
    """Inserta un reporte SOLO con foto verificada por IA (APROBADA).

    Cierre QA 13-dic-2026: sin imagen_base64 o sin verificacion APROBADA
    del Worker, el servidor rechaza (422). Ya no se aceptan reportes de
    solo texto ni URLs externas: la unica imagen persistida es la copia
    anonimizada (difuminada) generada en el VPS.
    """
    if not cuerpo.get("imagen_base64"):
        return 422, {"error": "Alerta Sede determinó que el reporte debe venir con una foto tomada con la cámara: no es válido"}
    verif = cuerpo.get("verificacion") or {}
    ia_estado = {"APROBADA": "APROBADA", "EN_REVISION": "EN_REVISION", "RECHAZADA": "RECHAZADA"}.get(
        verif.get("veredicto"), "PENDIENTE"
    )
    if ia_estado != "APROBADA":
        motivo = verif.get("motivo") or "sin verificación IA aprobada"
        return 422, {"error": f"Alerta Sede determinó que no es una foto válida: {motivo}"}
    lat, lng = cuerpo.get("latitud"), cuerpo.get("longitud")
    dist = distancia_m(lat, lng) if lat is not None and lng is not None else None
    # Regla de distancia ANTES de guardar: reporte sobre 9 km no se acepta ni se persiste.
    if dist is not None and dist > 9000:
        return 422, {"error": f"Alerta Sede determinó que el reporte está a {dist/1000:.1f} km de la sede (máximo 9 km): no es válido"}
    url_img = difuminar_y_guardar(
        cuerpo["imagen_base64"], verif.get("detecciones"), verif.get("hash_sha256")
    )
    anonimizada = True  # solo se persiste la version difuminada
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


def parametros_actuales():
    """Foto compacta de los 5 pilares al momento de autorizar (historial auditable)."""
    sem = semaforo()
    def serial(v):
        return v.isoformat() if isinstance(v, datetime) else v
    compacto = {}
    for clave, p in (sem.get("pilares") or {}).items():
        if not p:
            continue
        item = {"nivel": p.get("nivel"), "motivo": p.get("motivo"), "evaluated_at": serial(p.get("evaluated_at"))}
        for campo in (
            "intensidad_mm_h", "acum24_mm", "proyeccion_3h_mm", "proyeccion_max_mm_h", "proyeccion_prob_max",
            "noticias_recientes", "reportes_agrupados", "medios_distintos", "confirmacion_ops",
            "senapred_nivel", "gdacs_relevantes", "corte_confirmado", "edad_fuente_min",
            "verificados_vigentes", "agrupados_max", "edad_heartbeat_min",
        ):
            if campo in p:
                item[campo] = serial(p[campo])
        compacto[clave] = item
    return {
        "generado_at": sem.get("generado_at"),
        "nivel_global": sem.get("nivel_global"),
        "pilares": compacto,
    }


def autorizar_alerta(correo, sid, aprobar, medida=None, hora_medida=None, ip_origen=None):
    """Boton 2: solo VICERRECTOR (validado por el handler). Deja auditoria quien/cuando."""
    nuevo = "AUTORIZADA" if aprobar else "RECHAZADA"
    snapshot = None
    auditoria = None
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute("SELECT estado, detalle_json FROM solicitudes_alerta WHERE id=%s", (sid,))
            fila = db.fetchone()
            if not fila:
                return 404, {"error": "solicitud no encontrada"}
            if fila[0] != "PENDIENTE_VICERRECTOR":
                return 409, {"error": f"solicitud ya resuelta: {fila[0]}"}
            detalle = fila[1] if isinstance(fila[1], dict) else {}
            ahora_iso = datetime.now(timezone.utc).isoformat()
            if aprobar:
                # Respaldo histórico: qué parámetros había al momento de autorizar.
                snapshot = parametros_actuales()
                detalle = {**detalle, "parametros_al_autorizar": snapshot}
            # Sello de auditoría SHA-256 sobre la resolución (id, actor, instante, estado, medida/hora, nivel global).
            nivel_global = (snapshot or {}).get("nivel_global", "")
            cadena = f"{sid}|{correo}|{ahora_iso}|{nuevo}|{medida or ''}|{hora_medida or ''}|{nivel_global}"
            sello = hashlib.sha256(cadena.encode("utf-8")).hexdigest()
            auditoria = {
                "hash_sha256": sello,
                "resuelto_por": correo,
                "resuelto_at": ahora_iso,
                "estado": nuevo,
                "ip_origen": ip_origen,
            }
            detalle = {**detalle, "auditoria": auditoria}
            db.execute(
                """
                UPDATE solicitudes_alerta
                SET estado=%s, autorizada_por=%s, autorizada_at=now(),
                    medida=%s, hora_medida=%s, detalle_json=%s
                WHERE id=%s
                """,
                (nuevo, correo, medida, hora_medida, Jsonb(detalle), sid),
            )
        conn.commit()
    resp = {"id": sid, "estado": nuevo, "autorizada_por": correo, "medida": medida, "hora_medida": hora_medida, "auditoria": auditoria}
    if snapshot is not None:
        resp["parametros_al_autorizar"] = snapshot
    return 200, resp


CONSULTAS_BUSQUEDA = [
    "protesta Maipú", "manifestación Maipú", "corte Av. Pajaritos", "Metro Santiago Bueras cierre",
    "accidente Vespucio Sur", "choque Pajaritos Maipú", "colisión Camino a Melipilla", "accidente Maipú tránsito",
]
# Hitos criticos a menos de ~3 km de INACAP Sede Maipu (-33.5098, -70.7574).
# El RSS de Google News no trae coordenadas: el filtro <3 km es por hito conocido.
HITOS_3KM = ["pajaritos", "santiago bueras", "metro bueras", "plaza de maipu", "plaza maipu", "maipu", "vespucio", "camino a melipilla"]
EVENTOS_BUSQUEDA = [
    "protesta", "manifestacion", "corte", "bloqueo", "desvio", "cierre", "interrupcion", "evacuacion",
    "accidente", "choque", "colision", "pista cortada",
]


def _norm(texto):
    nfkd = unicodedata.normalize("NFKD", texto or "")
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower()


def buscar_noticias_cerca():
    """Busqueda manual bajo demanda (boton en la app): refresca el RSS ahora.

    Inserta noticias nuevas (dedup por enlace), actualiza el latido de la
    fuente y responde cuantas hay cerca de los hitos <3 km. El motor
    (cada 5 min) reclasifica P2/P3 con el latido fresco.
    """
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS noticias (
                    id BIGSERIAL PRIMARY KEY, titulo TEXT NOT NULL, enlace TEXT NOT NULL UNIQUE,
                    fuente TEXT, publicado_at TIMESTAMPTZ, consulta TEXT NOT NULL,
                    match_lugar BOOLEAN NOT NULL DEFAULT FALSE, match_evento BOOLEAN NOT NULL DEFAULT FALSE,
                    raw_json JSONB, captured_at TIMESTAMPTZ NOT NULL DEFAULT now()
                );
                CREATE TABLE IF NOT EXISTS fuentes_estado (
                    nombre TEXT PRIMARY KEY, ultima_ok TIMESTAMPTZ NOT NULL DEFAULT now(), detalle TEXT
                );
                """
            )
        conn.commit()
    encontradas = 0
    nuevas = 0
    cerca = 0
    consultas_ok = 0
    with conectar() as conn:
        for consulta in CONSULTAS_BUSQUEDA:
            qs = urllib.parse.urlencode({"q": consulta, "hl": "es-CL", "gl": "CL", "ceid": "CL:es-419"})
            req = urllib.request.Request(
                f"https://news.google.com/rss/search?{qs}",
                headers={"User-Agent": "AlertaSede-Capturador/1.0"},
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as r:
                    root = ET.fromstring(r.read())
                consultas_ok += 1
            except Exception:
                continue
            for item in root.findall(".//item"):
                titulo = (item.findtext("title") or "").strip()
                enlace = (item.findtext("link") or "").strip()
                if not titulo or not enlace:
                    continue
                encontradas += 1
                tnorm = _norm(titulo)
                match_lugar = any(k in tnorm for k in HITOS_3KM)
                match_evento = any(k in tnorm for k in EVENTOS_BUSQUEDA)
                if match_lugar:
                    cerca += 1
                try:
                    publicado = parsedate_to_datetime(item.findtext("pubDate") or "")
                    if publicado is not None and publicado.tzinfo is None:
                        publicado = publicado.replace(tzinfo=timezone.utc)
                except Exception:
                    publicado = None
                raw = {"title": titulo, "link": enlace, "pubDate": item.findtext("pubDate"),
                       "description": item.findtext("description"), "source": item.findtext("source")}
                with conn.cursor() as db:
                    cur = db.execute(
                        """
                        INSERT INTO noticias (titulo, enlace, fuente, publicado_at, consulta, match_lugar, match_evento, raw_json)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT (enlace) DO NOTHING
                        """,
                        (titulo, enlace, item.findtext("source"), publicado, consulta, match_lugar, match_evento, Jsonb(raw)),
                    )
                    nuevas += cur.rowcount
            conn.commit()
        if consultas_ok:
            with conn.cursor() as db:
                db.execute(
                    """
                    INSERT INTO fuentes_estado (nombre, ultima_ok, detalle) VALUES ('noticias_rss', now(), %s)
                    ON CONFLICT (nombre) DO UPDATE SET ultima_ok=now(), detalle=EXCLUDED.detalle
                    """,
                    (f"busqueda manual: {consultas_ok}/{len(CONSULTAS_BUSQUEDA)} consultas, {nuevas} nuevas, {cerca} cerca <3km",),
                )
            conn.commit()
    return {
        "consultas_ok": consultas_ok,
        "encontradas": encontradas,
        "nuevas": nuevas,
        "cerca_km": cerca,
        "actualizado_at": datetime.now(timezone.utc).isoformat(),
    }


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


def historial(horas=24):
    """Datos históricos agregados para el panel público parametros.tusitioya.cl.

    Solo lectura y sin correos de autores: series del Pilar 1, conteos de
    nivel por pilar, reportes y alertas dentro de la ventana pedida.
    """
    if horas not in (24, 168, 720):
        horas = 24
    paso = {24: 1, 168: 4, 720: 24}[horas]
    tablas = {
        "pilar1": "evaluaciones_pilar1",
        "pilar2": "evaluaciones_pilar2",
        "pilar3": "evaluaciones_pilar3",
        "pilar4": "evaluaciones_pilar4",
        "pilar5": "evaluaciones_pilar5",
    }
    with conectar() as conn:
        with conn.cursor() as db:
            db.execute(
                """
                WITH base AS (
                    SELECT evaluated_at, intensidad_mm_h, acum24_mm, proyeccion_3h_mm, nivel,
                           ROW_NUMBER() OVER (ORDER BY evaluated_at) AS rn
                    FROM evaluaciones_pilar1
                    WHERE evaluated_at >= now() - make_interval(hours => %s)
                )
                SELECT evaluated_at, intensidad_mm_h, acum24_mm, proyeccion_3h_mm, nivel
                FROM base WHERE (rn - 1) %% %s = 0 ORDER BY evaluated_at
                """,
                (horas, paso),
            )
            p1_serie = [
                dict(zip(["evaluated_at", "intensidad_mm_h", "acum24_mm", "proyeccion_3h_mm", "nivel"], f))
                for f in db.fetchall()
            ]
            niveles = {}
            for clave, tabla in tablas.items():
                db.execute(
                    f"SELECT nivel, COUNT(*) FROM {tabla} WHERE evaluated_at >= now() - make_interval(hours => %s) GROUP BY nivel",
                    (horas,),
                )
                niveles[clave] = {n: c for n, c in db.fetchall()}
            db.execute(
                "SELECT categoria, COUNT(*) FROM reportes_colaborativos WHERE fecha_creacion >= now() - make_interval(hours => %s) GROUP BY categoria ORDER BY COUNT(*) DESC",
                (horas,),
            )
            por_categoria = {c: n for c, n in db.fetchall()}
            db.execute(
                "SELECT estado, COUNT(*) FROM reportes_colaborativos WHERE fecha_creacion >= now() - make_interval(hours => %s) GROUP BY estado",
                (horas,),
            )
            por_estado = {e: n for e, n in db.fetchall()}
            db.execute(
                """
                SELECT id, categoria, descripcion, estado, ia_estado, votos_confirmacion, fecha_creacion
                FROM reportes_colaborativos
                WHERE fecha_creacion >= now() - make_interval(hours => %s)
                ORDER BY id DESC LIMIT 8
                """,
                (horas,),
            )
            ultimos_reportes = [
                dict(zip(["id", "categoria", "descripcion", "estado", "ia_estado", "votos_confirmacion", "fecha_creacion"], f))
                for f in db.fetchall()
            ]
            db.execute(
                "SELECT estado, COUNT(*) FROM solicitudes_alerta WHERE creada_at >= now() - make_interval(hours => %s) GROUP BY estado",
                (horas,),
            )
            alertas_por_estado = {e: n for e, n in db.fetchall()}
            db.execute(
                """
                SELECT id, titulo, estado, medida, hora_medida, creada_at, detalle_json
                FROM solicitudes_alerta
                WHERE creada_at >= now() - make_interval(hours => %s)
                ORDER BY id DESC LIMIT 8
                """,
                (horas,),
            )
            ultimas_alertas = [
                dict(zip(["id", "titulo", "estado", "medida", "hora_medida", "creada_at", "detalle"], f))
                for f in db.fetchall()
            ]
    return {
        "horas": horas,
        "generado_at": datetime.now(timezone.utc).isoformat(),
        "semaforo": semaforo(),
        "p1_serie": p1_serie,
        "niveles": niveles,
        "reportes": {
            "total": sum(por_estado.values()),
            "por_categoria": por_categoria,
            "por_estado": por_estado,
            "ultimos": ultimos_reportes,
        },
        "alertas": {
            "por_estado": alertas_por_estado,
            "ultimas": ultimas_alertas,
        },
    }


RECURSOS_HTML = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Alerta Sede · Recursos de presentación</title>
<style>
  *{box-sizing:border-box} body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;background:#0f172a;color:#e5edf5}
  header{background:linear-gradient(90deg,#111 0 34%,#5a5a5a 34% 43%,#c8102e 43% 52%,#fff 52%);color:#fff;padding:14px 18px}
  header b{font-size:1.15rem}
  main{max-width:880px;margin:0 auto;padding:22px 18px 44px}
  h1{font-size:1.5rem;margin:.2em 0 .4em}
  .sub{color:#9fb2c8;margin-bottom:20px}
  .card{background:#1c2b3d;border:1px solid #35527a;border-radius:14px;padding:16px;margin:14px 0}
  .card h2{margin:.1em 0 .3em;font-size:1.05rem}
  .card p{color:#b9cbdd;margin:.2em 0 .7em;line-height:1.45}
  a.btn{display:inline-block;background:#c8102e;color:#fff;text-decoration:none;font-weight:700;border-radius:10px;padding:12px 18px;margin:2px 6px 2px 0}
  a.btn.alt{background:#24507f}
  a.btn.gh{background:#334155}
  code{background:#0b1220;padding:2px 7px;border-radius:6px}
  .ok{color:#4ade80;font-weight:700}
  footer{max-width:880px;margin:0 auto;padding:0 18px 28px;color:#7d93ab;font-size:.86rem}
</style>
</head>
<body>
<header><b>INACAP · TIHV43 · Proyecto Integrado — Alerta Sede</b></header>
<main>
  <h1>🚨 Presentar hoy — Plan C online</h1>
  <p class="sub">Esta página es tu respaldo online: abre la presentación sin disco ni proyector.</p>

  <div class="card">
    <h2>🎬 Presentación (14 láminas)</h2>
    <p>Abrir en el navegador del PC de la sala o en tu teléfono. Es la versión web de respaldo; la oficial es el PPTX.</p>
    <a class="btn" href="https://alexispferrada-wq.github.io/alerta-sede/presentacion/" target="_blank" rel="noopener">Abrir presentación web</a>
    <a class="btn alt" href="https://raw.githubusercontent.com/alexispferrada-wq/alerta-sede/main/docs/u3/presentacion/Presentacion_ProyectoIntegrado_AlertaSede.pptx" target="_blank" rel="noopener">Bajar PPTX</a>
  </div>

  <div class="card">
    <h2>📊 Sistema en vivo</h2>
    <p>Panel con los 5 pilares actualizados cada 5 minutos y la API pública del semáforo.</p>
    <a class="btn" href="https://parametros.tusitioya.cl" target="_blank" rel="noopener">Panel en vivo</a>
    <a class="btn alt" href="https://alertasede.tusitioya.cl/api/semaforo" target="_blank" rel="noopener">API /api/semaforo</a>
  </div>

  <div class="card">
    <h2>📱 App Android — respaldo en pantalla</h2>
    <p>Demo clicable del flujo por roles (alumno → Admin → Vicerrector), por si el teléfono no se ve bien en el proyector.</p>
    <a class="btn" href="https://alexispferrada-wq.github.io/alerta-sede/demo/" target="_blank" rel="noopener">Abrir demo Android simulada</a>
  </div>

  <div class="card">
    <h2>🐙 Código, evidencia y examen</h2>
    <p>Repositorio público con código, QA, guía de exposición y examen de entrenamiento.</p>
    <a class="btn gh" href="https://github.com/alexispferrada-wq/alerta-sede" target="_blank" rel="noopener">GitHub — alerta-sede</a>
    <a class="btn gh" href="https://github.com/users/alexispferrada-wq/projects/3" target="_blank" rel="noopener">Kanban del proyecto</a>
  </div>

  <div class="card">
    <h2>✅ Estado del servidor <span class="ok">(verificado al cargar)</span></h2>
    <p id="estado">Consultando la API…</p>
  </div>
</main>
<footer>Alerta Sede · Alexis Ferrada Pérez (G08) · INACAP Sede Maipú · Los datos “en vivo” salen de la misma API que usa la app.</footer>
<script>
fetch("https://alertasede.tusitioya.cl/api/semaforo",{cache:"no-store"}).then(r=>r.json()).then(d=>{
  document.getElementById("estado").innerHTML="API OK · Nivel global: <b>"+d.nivel_global+"</b> · Generado: "+d.generado_at;
}).catch(e=>{document.getElementById("estado").textContent="API: sin respuesta ("+e+"). Revisa la conexión.";});
</script>
</body>
</html>
'''

PANEL_HTML = r'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Alerta Sede · Parámetros históricos</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; }
  html { scroll-behavior:smooth; }
  body { margin:0; font-family:'Poppins',system-ui,sans-serif; background:#f2f5f9; color:#1c1b1f; }
  .navbar { position:sticky; top:0; z-index:10; background:#000; color:#fff; display:flex; flex-wrap:wrap; gap:10px; align-items:center; padding:10px 20px; box-shadow:0 2px 10px rgba(0,0,0,.25); }
  .navbar .brand { font-weight:700; letter-spacing:.04em; }
  .navbar .brand .dot { color:#ff5252; }
  .navbar nav { display:flex; flex-wrap:wrap; gap:4px; margin-left:8px; }
  .navbar nav a { color:#d7e6f9; text-decoration:none; font-size:13px; font-weight:600; padding:7px 12px; border-radius:999px; }
  .navbar nav a:hover { background:#2f6fbe; color:#fff; }
  .navbar .badge { margin-left:auto; background:#2f6fbe; color:#fff; font-size:11px; font-weight:700; padding:6px 12px; border-radius:999px; }
  .hero { background:linear-gradient(120deg,#081f3d 0%,#123c72 35%,#2f6fbe 70%,#5b8dc9 100%); color:#fff; padding:28px 22px 24px; }
  .hero-inner { max-width:1180px; margin:0 auto; }
  .hero h1 { margin:0; font-size:30px; line-height:1.15; }
  .hero .sub { margin:6px 0 0; color:#cfe2f8; font-size:14px; }
  .hero-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:10px; margin-top:18px; }
  .hero-card { background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.25); border-radius:14px; padding:12px 14px; backdrop-filter:blur(4px); }
  .hero-card .t { font-size:10px; text-transform:uppercase; letter-spacing:.09em; color:#a9c8ee; font-weight:700; }
  .hero-card .v { font-size:14px; font-weight:600; margin-top:3px; }
  .hero-card .s { font-size:11px; color:#cfe2f8; }
  .wrap { max-width:1180px; margin:0 auto; padding:18px 16px 40px; }
  section[id] { scroll-margin-top:96px; }
  .toolbar { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:6px 0 16px; }
  .toolbar button { font-family:inherit; border:0; border-radius:999px; padding:9px 18px; font-weight:600; cursor:pointer; background:#dbe7f7; color:#123c72; }
  .toolbar button.activo { background:#2f6fbe; color:#fff; }
  .toolbar .live { margin-left:auto; font-size:12px; color:#5b6b82; }
  .global { border-radius:16px; padding:18px 20px; color:#fff; margin-bottom:14px; }
  .global .n { font-size:36px; font-weight:700; line-height:1.1; }
  .global .m { font-size:14px; opacity:.95; margin-top:4px; }
  .kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:10px; margin-bottom:14px; }
  .kpi { background:#fff; border-radius:14px; padding:14px; box-shadow:0 1px 4px rgba(16,42,82,.08); border-top:4px solid #2f6fbe; }
  .kpi:nth-child(2) { border-top-color:#e6a817; } .kpi:nth-child(3) { border-top-color:#5b8dc9; }
  .kpi:nth-child(4) { border-top-color:#1b7a3d; } .kpi:nth-child(5) { border-top-color:#c2185b; }
  .kpi:nth-child(6) { border-top-color:#78909c; }
  .kpi .t { font-size:11px; color:#66788f; text-transform:uppercase; letter-spacing:.06em; }
  .kpi .v { font-size:22px; font-weight:700; margin-top:3px; }
  .kpi .s { font-size:11px; color:#66788f; }
  .card { background:#fff; border-radius:16px; padding:16px 18px; box-shadow:0 1px 4px rgba(16,42,82,.08); margin-bottom:14px; }
  .card h2 { margin:0 0 4px; font-size:16px; border-left:5px solid #2f6fbe; padding-left:10px; }
  #lluviaCard h2 { border-left-color:#5b8dc9; } #pilaresCard h2 { border-left-color:#e6a817; }
  #reportesCard h2 { border-left-color:#1b7a3d; } #alertasCard h2 { border-left-color:#c2185b; }
  .card .sub { margin:0 0 10px; font-size:12px; color:#66788f; }
  canvas { width:100%; height:230px; display:block; }
  .chip { display:inline-block; padding:2px 10px; border-radius:999px; color:#fff; font-size:11px; font-weight:700; }
  .ROJA { background:#c62828; } .AMARILLA { background:#e6a817; } .VERDE { background:#1b7a3d; }
  .SIN_DATOS { background:#78909c; } .PENDIENTE_VICERRECTOR { background:#2f6fbe; }
  .AUTORIZADA { background:#1b7a3d; } .RECHAZADA { background:#8e1616; } .VERIFICADO_COMUNIDAD { background:#1b7a3d; }
  .EN_VALIDACION { background:#e6a817; } .DESCARTADO { background:#78909c; }
  table { width:100%; border-collapse:collapse; font-size:13px; }
  th, td { text-align:left; padding:7px 8px; border-bottom:1px solid #e5ecf5; }
  th { color:#52677f; font-size:11px; text-transform:uppercase; letter-spacing:.05em; }
  .bar-row { display:grid; grid-template-columns:190px 1fr 44px; gap:10px; align-items:center; font-size:13px; margin:6px 0; }
  .bar-track { background:#e8eff8; border-radius:999px; height:14px; overflow:hidden; }
  .bar-fill { background:#2f6fbe; height:100%; border-radius:999px; }
  .motivo { border-left:4px solid #2f6fbe; background:#f7fafd; border-radius:0 10px 10px 0; padding:10px 12px; margin:8px 0; }
  .motivo b { font-size:13px; } .motivo p { margin:3px 0; font-size:13px; } .motivo small { color:#66788f; }
  .pilares-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(320px,1fr)); gap:12px; }
  .pilar-card { border:1px solid #dce6f2; border-top:5px solid #2f6fbe; border-radius:14px; padding:14px; background:#fbfdff; }
  .pilar-card.p2 { border-top-color:#7b5ea7; } .pilar-card.p3 { border-top-color:#e6a817; }
  .pilar-card.p4 { border-top-color:#c2185b; } .pilar-card.p5 { border-top-color:#1b7a3d; }
  .pilar-card h3 { margin:0 0 8px; font-size:15px; display:flex; justify-content:space-between; align-items:center; gap:8px; }
  .metrics { display:grid; grid-template-columns:1fr 1fr; gap:8px; margin:8px 0; }
  .metric { background:#fff; border:1px solid #e3ebf5; border-radius:10px; padding:8px 10px; }
  .metric .t { font-size:10px; color:#66788f; text-transform:uppercase; letter-spacing:.05em; }
  .metric .v { font-size:16px; font-weight:700; }
  .porque { font-size:13px; background:#eef4fc; border-radius:10px; padding:10px 12px; margin-top:8px; }
  .porque b { color:#123c72; }
  .umbral { font-size:11px; color:#66788f; margin-top:6px; }
  footer { text-align:center; color:#71839c; font-size:12px; margin-top:8px; }
  .err { background:#fdecec; color:#8e1616; border-radius:12px; padding:12px 16px; font-size:13px; }
</style>
</head>
<body>
<div class="navbar">
  <div class="brand"><span class="dot">●</span> ALERTA SEDE · MAIPÚ</div>
  <nav>
    <a href="#resumen">Resumen</a>
    <a href="#lluviaCard">Lluvia</a>
    <a href="#pilaresCard">Pilares</a>
    <a href="#reportesCard">Reportes</a>
    <a href="#alertasCard">Alertas</a>
    <a href="https://alertasede.tusitioya.cl/health" target="_blank" rel="noopener">API en vivo</a>
  </nav>
  <div class="badge">INACAP · SEDE MAIPÚ</div>
</div>
<header class="hero">
  <div class="hero-inner">
    <h1>Alerta Sede — Parámetros históricos</h1>
    <p class="sub">Ecosistema multi-riesgo y respuesta de emergencias · Datos reales del servidor VPS (capturas cada 5 minutos) · Panel de evidencia para evaluación</p>
    <div class="hero-grid">
      <div class="hero-card"><div class="t">Asignatura</div><div class="v">Proyecto Integrado · TIHV43</div><div class="s">Sección V-FB50-N4-P14-C1/V · Maipú FB5</div></div>
      <div class="hero-card"><div class="t">Estudiante</div><div class="v">Alexis Ferrada Pérez</div><div class="s">Grupo G08 · Área TI y Ciberseguridad</div></div>
      <div class="hero-card"><div class="t">Docente evaluador</div><div class="v">Manuel Esteban Rojas Villarroel</div><div class="s">Evaluación Sumativa 03 · Evidencia en vivo</div></div>
      <div class="hero-card"><div class="t">Sistema</div><div class="v">alertasede.tusitioya.cl</div><div class="s">5 pilares · Doble Botón · VPS + Cloudflare</div></div>
    </div>
  </div>
</header>
<div class="wrap">
  <div class="toolbar">
    <button id="b24" class="activo">Últimas 24 h</button>
    <button id="b168">Últimos 7 días</button>
    <button id="b720">Últimos 30 días</button>
    <span class="live" id="liveTxt">Cargando…</span>
  </div>
  <div id="errBox"></div>
  <section class="kpis" id="kpis"></section>
  <section class="card" id="resumen">
    <h2>Resumen del semáforo — cómo se calcula el global</h2>
    <p class="sub">El nivel global es <b>el pilar de mayor nivel</b> (máximo), no una suma: dos pilares en Amarilla siguen siendo <b>Amarilla global</b>. Para Roja, algún pilar debe estar en Roja.</p>
    <p style="font-size:18px; margin:6px 0;">Nivel global ahora: <span id="globalNivel" class="chip">—</span></p>
    <p id="globalMotivo" style="margin:4px 0 0; font-size:14px;">Esperando datos del servidor…</p>
    <p class="sub" style="margin-top:8px;">Primero mira los KPI de lluvia de arriba (acumulado, intensidad y proyección). Abajo, cada pilar muestra qué mide, sus valores actuales y por qué está en ese nivel.</p>
  </section>
  <section class="card" id="lluviaCard">
    <h2>Lluvia — acumulado 24 h (mm) y intensidad (mm/h)</h2>
    <p class="sub">Cada evaluación del Pilar 1 en la ventana. La proyección de 3 h se muestra en el detalle del motivo.</p>
    <canvas id="chartAcum" width="1000" height="230"></canvas>
    <canvas id="chartInt" width="1000" height="230"></canvas>
  </section>
  <section class="card" id="pilaresCard">
    <h2>Detalle por pilar — qué mide y por qué está en ese nivel</h2>
    <p class="sub">Cada tarjeta muestra los parámetros actuales del pilar, el motivo del motor y la regla aplicada. Es el mismo detalle que se ve al tocar un pilar en la app.</p>
    <div id="motivos" class="pilares-grid"></div>
  </section>
  <section class="card">
    <h2>Conteo de niveles por pilar (ventana)</h2>
    <div id="niveles"></div>
  </section>
  <section class="card" id="reportesCard">
    <h2>Reportes de la comunidad</h2>
    <p class="sub">Por categoría en la ventana y últimos 8 reportes (sin correos, por privacidad).</p>
    <div id="repBars"></div>
    <div id="repList" style="margin-top:12px"></div>
  </section>
  <section class="card" id="alertasCard">
    <h2>Alertas del Doble Botón</h2>
    <p class="sub">Admin eleva (Botón 1) → Vicerrector autoriza con medida y hora (Botón 2).</p>
    <div id="alertas"></div>
  </section>
  <footer>Fuente: PostgreSQL del VPS · alertasede.tusitioya.cl · Se actualiza solo cada 60 segundos · Panel de demostración académica<br>TIHV43 Proyecto Integrado — Alexis Ferrada Pérez (G08) · Docente: Manuel Esteban Rojas Villarroel · INACAP Sede Maipú</footer>
</div>
<script>
const API = '';
let HORAS = 24, ULTIMO = null;
const COL = { ROJA:'#c62828', AMARILLA:'#e6a817', VERDE:'#1b7a3d', SIN_DATOS:'#78909c' };
const CLAVES = { pilar1_lluvia:'1 · Lluvia', pilar2_protestas:'2 · Protestas', pilar3_accidentes:'3 · Accidentes', pilar4_alertas_oficiales:'4 · Alertas oficiales', pilar5_reportes:'5 · Reportes de alumnos' };
const NOMBRES = { pilar1:'1 · Lluvia', pilar2:'2 · Protestas', pilar3:'3 · Accidentes', pilar4:'4 · Alertas oficiales', pilar5:'5 · Reportes de alumnos' };
function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
function fdate(x){ if(!x) return '—'; const d=new Date(x); return isNaN(d)? String(x) : d.toLocaleString('es-CL'); }
function num(v,dec){ return (v==null||isNaN(v)) ? '—' : Number(v).toFixed(dec==null?1:dec); }
function chip(v){ const lbl = v==='SIN_DATOS' ? 'EN ESPERA' : v; return '<span class="chip '+esc(v)+'">'+esc(lbl)+'</span>'; }
function ajustar(canvas){
  const r = canvas.getBoundingClientRect(), dpr = window.devicePixelRatio||1;
  canvas.width = Math.max(300, Math.round(r.width*dpr));
  canvas.height = Math.round(230*dpr);
  const ctx = canvas.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  return [ctx, r.width, 230];
}
function ejes(ctx,W,H,maxV,unidad){
  ctx.clearRect(0,0,W,H);
  ctx.strokeStyle='#dbe4f0'; ctx.fillStyle='#71839c'; ctx.font='11px Poppins, sans-serif'; ctx.lineWidth=1;
  for(let i=0;i<=4;i++){ const y=18+(H-40)*i/4; ctx.beginPath(); ctx.moveTo(44,y); ctx.lineTo(W-8,y); ctx.stroke();
    ctx.fillText(String(Math.round(maxV*(1-i/4))), 6, y+4); }
  ctx.fillText(unidad, 44, 13);
}
function linea(ctx,W,H,pts,color){
  if(!pts.length) return;
  const maxV = Math.max(...pts.map(p=>p[1]), 1)*1.15;
  ejes(ctx,W,H,maxV,'mm');
  ctx.beginPath();
  pts.forEach((p,i)=>{ const x=44+(W-52)*(pts.length===1?0.5:i/(pts.length-1)); const y=18+(H-40)*(1-p[1]/maxV); i?ctx.lineTo(x,y):ctx.moveTo(x,y); });
  ctx.strokeStyle=color; ctx.lineWidth=2.5; ctx.stroke();
  ctx.lineTo(44+(W-52), H-22); ctx.lineTo(44, H-22); ctx.closePath();
  ctx.fillStyle=color+'22'; ctx.fill();
}
function barras(ctx,W,H,pts){
  if(!pts.length) return;
  const maxV = Math.max(...pts.map(p=>p[1]), 1)*1.30;
  ejes(ctx,W,H,maxV,'mm/h');
  const paso = (W-52)/pts.length, ancho = Math.max(1, Math.min(10, paso*0.62));
  pts.forEach((p,i)=>{ const x=44+paso*i+(paso-ancho)/2; const h=(H-40)*p[1]/maxV;
    ctx.fillStyle=COL[p[2]]||'#78909c'; ctx.fillRect(x, H-22-h, ancho, Math.max(1,h)); });
}
function diezmar(arr, clave, nivelClave){
  const maxP=220; if(!arr.length) return [];
  const paso=Math.max(1, Math.ceil(arr.length/maxP)); const out=[];
  for(let i=0;i<arr.length;i+=paso){ const v=arr[i][clave]; out.push([arr[i].evaluated_at, v==null?0:Number(v), nivelClave?arr[i][nivelClave]:'']); }
  return out;
}
function metrica(t,v){ return '<div class="metric"><div class="t">'+esc(t)+'</div><div class="v">'+esc(v)+'</div></div>'; }
function detallePilar(k,p){
  const n = p.nivel;
  const cls = k==='pilar2_protestas'?'p2':k==='pilar3_accidentes'?'p3':k==='pilar4_alertas_oficiales'?'p4':k==='pilar5_reportes'?'p5':'';
  let mets='', porque='', umbral='';
  if(k==='pilar1_lluvia'){
    mets = metrica('Intensidad ahora', num(p.intensidad_mm_h)+' mm/h') + metrica('Acumulado 24 h', num(p.acum24_mm)+' mm')
         + metrica('Proyección 3 h', num(p.proyeccion_3h_mm)+' mm') + metrica('Prob. máx. 3 h', num(p.proyeccion_prob_max,0)+'%');
    if(n==='SIN_DATOS') porque='La última muestra meteorológica tiene más de 30 minutos: por seguridad no se afirma Verde.';
    else if(p.intensidad_mm_h>=12) porque='Está en ROJA porque la intensidad ('+num(p.intensidad_mm_h)+' mm/h) supera el umbral de 12 mm/h.';
    else if(p.acum24_mm>=40) porque='Está en ROJA porque el acumulado 24 h ('+num(p.acum24_mm)+' mm) supera 40 mm.';
    else if(p.intensidad_mm_h>5) porque='Está en AMARILLA porque la intensidad ('+num(p.intensidad_mm_h)+' mm/h) supera 5 mm/h.';
    else if(p.acum24_mm>=20) porque='Está en AMARILLA porque el acumulado 24 h ('+num(p.acum24_mm)+' mm) llegó a 20 mm, aunque ahora llueva poco ('+num(p.intensidad_mm_h)+' mm/h). La proyección suma '+num(p.proyeccion_3h_mm)+' mm en 3 h.';
    else if(p.proyeccion_max_mm_h>5 || (p.proyeccion_3h_mm>=3 && p.proyeccion_prob_max>=70)) porque='Está en AMARILLA por precaución: el pronóstico de las próximas 3 h supera el umbral de proyección, aunque todavía no haya llovido esa cantidad.';
    else porque='Está en VERDE porque ningún reloj superó su umbral: intensidad bajo 5 mm/h, acumulado bajo 20 mm y proyección débil en 3 h.';
    umbral='Regla: Amarilla si intensidad >5 mm/h o acumulado ≥20 mm · Roja si ≥12 mm/h o ≥40 mm · Sin datos si la muestra supera 30 min.';
  } else if(k==='pilar2_protestas'){
    mets = metrica('Noticias recientes', String(p.noticias_recientes||0)) + metrica('Alumnos agrupados', String(p.reportes_agrupados||0))
         + metrica('Confirmado por Operaciones', p.confirmacion_ops?'Sí':'No') + metrica('Ventana', '3 h');
    if(n==='SIN_DATOS') porque='La fuente de noticias no responde hace más de 60 minutos: no se afirma Verde sin datos.';
    else if(p.confirmacion_ops) porque='Está en ROJA porque Operaciones confirmó el corte en terreno.';
    else if(p.noticias_recientes>=1 && p.reportes_agrupados>=3) porque='Está en ROJA por señal corroborada: noticia reciente más al menos 3 alumnos reportando lo mismo.';
    else if(p.noticias_recientes>=1) porque='Está en AMARILLA porque hay una señal creíble: una noticia reciente en un lugar crítico.';
    else if(p.reportes_agrupados>=3) porque='Está en AMARILLA porque al menos 3 alumnos distintos reportaron el mismo incidente.';
    else porque='Está en VERDE porque no hay señales recientes en lugares críticos: sin noticias de protesta ni grupos de alumnos en la ventana de 3 horas.';
    umbral='Regla: Amarilla con 1 señal · Roja con noticia + reportes agrupados u Operaciones · Sin datos si la fuente supera 60 min.';
  } else if(k==='pilar3_accidentes'){
    mets = metrica('Noticias recientes', String(p.noticias_recientes||0)) + metrica('Medios distintos', String(p.medios_distintos||0))
         + metrica('Alumnos agrupados', String(p.reportes_agrupados||0)) + metrica('Confirmado por Operaciones', p.confirmacion_ops?'Sí':'No');
    if(n==='SIN_DATOS') porque='La fuente de noticias no responde hace más de 60 minutos: no se afirma Verde sin datos.';
    else if(p.confirmacion_ops) porque='Está en ROJA porque Operaciones confirmó pista cortada o congestión extrema.';
    else if(p.medios_distintos>=2) porque='Está en ROJA porque dos medios distintos publicaron el mismo accidente.';
    else if(p.noticias_recientes>=1 && p.reportes_agrupados>=3) porque='Está en ROJA por señal corroborada: noticia reciente más reportes agrupados de alumnos.';
    else if(p.noticias_recientes>=1) porque='Está en AMARILLA porque hay una señal: una noticia reciente de accidente en eje crítico.';
    else if(p.reportes_agrupados>=3) porque='Está en AMARILLA porque al menos 3 alumnos reportaron el mismo accidente.';
    else porque='Está en VERDE porque no hay accidentes recientes en ejes críticos dentro de la ventana de 3 horas.';
    umbral='Regla: Amarilla con 1 señal · Roja con 2 medios, noticia + reportes u Operaciones · Sin datos si la fuente supera 60 min.';
  } else if(k==='pilar4_alertas_oficiales'){
    mets = metrica('SENAPRED', p.senapred_nivel||'Sin alerta') + metrica('GDACS relevantes', String(p.gdacs_relevantes||0))
         + metrica('Corte confirmado', p.corte_confirmado?'Sí':'No') + metrica('Fuente hace', num(p.edad_fuente_min,0)+' min');
    if(n==='SIN_DATOS') porque='La fuente oficial no se actualiza hace más de 120 minutos: no se afirma Verde sin datos.';
    else if(p.senapred_nivel==='ROJA') porque='Está en ROJA porque SENAPRED tiene Alerta Roja comunal vigente: es directa, sin corroborar.';
    else if(p.senapred_nivel==='AMARILLA') porque='Está en AMARILLA porque SENAPRED tiene Alerta Amarilla comunal vigente.';
    else if(p.gdacs_relevantes>=1) porque='Está en AMARILLA porque GDACS marca un evento relevante en Chile.';
    else if(p.corte_confirmado) porque='Está en AMARILLA porque hay un corte masivo confirmado en el sector.';
    else porque='Está en VERDE porque ninguna autoridad oficial tiene alerta vigente relevante para la sede.';
    umbral='Regla: SENAPRED manda directo · GDACS/corte confirmado = Amarilla · Rige hasta que la autoridad la levanta.';
  } else {
    mets = metrica('Verificados vigentes', String(p.verificados_vigentes||0)) + metrica('Agrupados máx.', String(p.agrupados_max||0))
         + metrica('Umbral verificado', '≥5 votos') + metrica('Ventana', '3 h');
    if(n==='SIN_DATOS') porque='La API de reportes no reporta actividad hace más de 60 minutos.';
    else if(p.verificados_vigentes>=1) porque='Está en ROJA porque hay al menos un reporte verificado por la comunidad (5 o más votos netos) dentro de 3 horas.';
    else if(p.agrupados_max>=3) porque='Está en AMARILLA porque al menos 3 alumnos distintos reportaron el mismo incidente con foto válida.';
    else porque='Está en VERDE porque no hay grupos de 3 o más alumnos ni reportes verificados vigentes.';
    umbral='Regla: Amarilla con ≥3 alumnos agrupados · Roja con 1 verificado por la comunidad (≥5 votos) · Solo cuentan fotos validadas y anonimizadas.';
  }
  return '<div class="pilar-card '+cls+'"><h3>'+esc(CLAVES[k])+' '+chip(n)+'</h3>'
    + '<div class="metrics">'+mets+'</div>'
    + '<div class="porque"><b>Por qué está en '+esc(n==='SIN_DATOS'?'EN ESPERA':n)+':</b> '+esc(porque)+'</div>'
    + '<p style="font-size:13px; margin:8px 0 2px;"><b>Motivo del motor:</b> '+esc(p.motivo)+'</p>'
    + '<div class="umbral">'+esc(umbral)+'</div>'
    + '<small style="color:#66788f">Actualizado: '+esc(fdate(p.evaluated_at))+'</small></div>';
}
function render(d){
  ULTIMO = d;
  const sema = d.semaforo || {}, g = sema.nivel_global || 'SIN_DATOS';
  const gn = document.getElementById('globalNivel'); gn.textContent = (g==='SIN_DATOS'?'EN ESPERA':g); gn.className = 'chip ' + g;
  const pilares = sema.pilares || {};
  let manda='', mejor=-1;
  const orden = {ROJA:3, AMARILLA:2, SIN_DATOS:1, VERDE:0};
  Object.keys(CLAVES).forEach(k=>{ const p=pilares[k]; if(p && (orden[p.nivel]||0)>mejor){ mejor=orden[p.nivel]||0; manda=k; } });
  const mp = pilares[manda] || {};
  document.getElementById('globalMotivo').textContent = (manda? (CLAVES[manda]+': '+mp.motivo) : 'Sin datos') + ' · Actualizado ' + fdate(sema.generado_at);
  document.getElementById('liveTxt').textContent = 'Actualizado: ' + fdate(d.generado_at) + ' · Ventana: ' + d.horas + ' h';
  const serie = d.p1_serie || [];
  const ult = serie.length? serie[serie.length-1] : {};
  const reps = d.reportes || {}, alerts = d.alertas || {};
  const kpis = [
    ['Lluvia acumulada 24 h', num(ult.acum24_mm) + ' mm', 'Pilar 1'],
    ['Intensidad ahora', num(ult.intensidad_mm_h) + ' mm/h', 'últimos 15 min ×4'],
    ['Proyección 3 h', num(ult.proyeccion_3h_mm) + ' mm', 'pronóstico Open-Meteo'],
    ['Reportes verificados', String((reps.por_estado||{}).VERIFICADO_COMUNIDAD||0), 'en la ventana'],
    ['Alertas autorizadas', String((alerts.por_estado||{}).AUTORIZADA||0), 'Doble Botón'],
    ['Evaluaciones P1', String(serie.length), 'en la ventana']
  ];
  document.getElementById('kpis').innerHTML = kpis.map(k=>'<div class="kpi"><div class="t">'+esc(k[0])+'</div><div class="v">'+esc(k[1])+'</div><div class="s">'+esc(k[2])+'</div></div>').join('');
  const [c1,W1,H1] = ajustar(document.getElementById('chartAcum'));
  linea(c1,W1,H1,diezmar(serie,'acum24_mm'),'#2f6fbe');
  const [c2,W2,H2] = ajustar(document.getElementById('chartInt'));
  barras(c2,W2,H2,diezmar(serie,'intensidad_mm_h','nivel'));
  document.getElementById('motivos').innerHTML = Object.keys(CLAVES).map(k=>{
    const p=pilares[k]; if(!p) return '';
    return detallePilar(k,p);
  }).join('') || '<p>Sin datos.</p>';
  const niveles = d.niveles || {};
  let th = '<table><tr><th>Pilar</th><th>ROJA</th><th>AMARILLA</th><th>VERDE</th><th>SIN DATOS</th><th>Total</th></tr>';
  Object.keys(NOMBRES).forEach(k=>{ const n=niveles[k]||{}; const tot=Object.values(n).reduce((a,b)=>a+b,0);
    th += '<tr><td>'+esc(NOMBRES[k])+'</td><td>'+(n.ROJA||0)+'</td><td>'+(n.AMARILLA||0)+'</td><td>'+(n.VERDE||0)+'</td><td>'+(n.SIN_DATOS||0)+'</td><td><b>'+tot+'</b></td></tr>'; });
  document.getElementById('niveles').innerHTML = th + '</table>';
  const cats = reps.por_categoria || {}, maxCat = Math.max(1, ...Object.values(cats));
  document.getElementById('repBars').innerHTML = Object.keys(cats).length ? Object.entries(cats).map(([c,n])=>
    '<div class="bar-row"><span>'+esc(c)+'</span><div class="bar-track"><div class="bar-fill" style="width:'+Math.round(100*n/maxCat)+'%"></div></div><span>'+n+'</span></div>').join('') : '<p>Sin reportes en la ventana.</p>';
  const ultReps = reps.ultimos || [];
  document.getElementById('repList').innerHTML = ultReps.length ? '<table><tr><th>#</th><th>Categoría</th><th>IA</th><th>Estado</th><th>Votos</th><th>Fecha</th></tr>' +
    ultReps.map(r=>'<tr><td>'+r.id+'</td><td>'+esc(r.categoria)+'</td><td>'+esc(r.ia_estado||'—')+'</td><td>'+chip(r.estado)+'</td><td>'+esc(r.votos_confirmacion)+'</td><td>'+esc(fdate(r.fecha_creacion))+'</td></tr>').join('') + '</table>' : '';
  const ultA = alerts.ultimas || [];
  document.getElementById('alertas').innerHTML = ultA.length ? '<table><tr><th>#</th><th>Título</th><th>Estado</th><th>Medida / hora · parámetros al autorizar</th><th>Creada</th></tr>' +
    ultA.map(a=>{
      const pa = a.detalle && a.detalle.parametros_al_autorizar;
      const cortos = {pilar1_lluvia:'P1 Lluvia', pilar2_protestas:'P2 Protestas', pilar3_accidentes:'P3 Accidentes', pilar4_alertas_oficiales:'P4 Oficiales', pilar5_reportes:'P5 Reportes'};
      const snap = pa ? '<br><small>Parámetros al autorizar ('+esc(fdate(pa.generado_at))+'): Global '+esc(pa.nivel_global)+' · ' + Object.entries(pa.pilares||{}).map(([k,v])=>esc(cortos[k]||k)+' '+esc(v.nivel)).join(' · ') + '</small>' : '';
      const aud = a.detalle && a.detalle.auditoria && a.detalle.auditoria.hash_sha256 ? '<br><small>Sello SHA-256: '+esc(String(a.detalle.auditoria.hash_sha256).slice(0,16))+'…</small>' : '';
      return '<tr><td>'+a.id+'</td><td>'+esc(a.titulo)+'</td><td>'+chip(a.estado)+'</td><td>'+esc((a.medida||'—') + (a.hora_medida? ' · '+a.hora_medida:'')) + snap + aud + '</td><td>'+esc(fdate(a.creada_at))+'</td></tr>';
    }).join('') + '</table>' : '<p>Sin alertas en la ventana.</p>';
}
async function cargar(){
  try {
    const r = await fetch(API + '/api/historial?horas=' + HORAS, {cache:'no-store'});
    if(!r.ok) throw new Error('HTTP ' + r.status);
    const d = await r.json();
    document.getElementById('errBox').innerHTML='';
    render(d);
  } catch(e) {
    document.getElementById('errBox').innerHTML = '<div class="err">No se pudo cargar el historial ('+esc(e.message)+'). Revisa la conexión y toca Actualizar.</div>';
  }
}
function setHoras(h){
  HORAS=h;
  [24,168,720].forEach(x=>document.getElementById('b'+x).classList.toggle('activo', x===h));
  cargar();
}
document.getElementById('b24').onclick=()=>setHoras(24);
document.getElementById('b168').onclick=()=>setHoras(168);
document.getElementById('b720').onclick=()=>setHoras(720);
window.addEventListener('resize', ()=>{ if(ULTIMO) render(ULTIMO); });
cargar(); setInterval(cargar, 60000);
</script>
</body>
</html>
'''


class Handler(BaseHTTPRequestHandler):
    def _json(self, codigo, cuerpo):
        data = json.dumps(cuerpo, default=jsonable, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _html(self, codigo, cuerpo):
        data = cuerpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        ruta = self.path.split("?")[0]
        host = self.headers.get("Host", "")
        try:
            if ruta == "/panel" or (ruta == "/" and host.lower().startswith("parametros")):
                self._html(200, PANEL_HTML)
            elif ruta == "/" and host.lower().startswith("recursos"):
                self._html(200, RECURSOS_HTML)
            elif ruta in ("/health", "/"):
                self._json(200, {"ok": True, "servicio": "api-semaforo"})
            elif ruta == "/api/historial":
                horas_q = parse_qs(urlparse(self.path).query).get("horas", ["24"])[0]
                try:
                    horas = int(horas_q)
                except ValueError:
                    horas = 24
                self._json(200, historial(horas))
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
            elif self.path == "/api/noticias/buscar":
                correo = usuario_desde_token(self.headers.get("Authorization", ""))
                if correo is None:
                    self._json(401, {"error": "token invalido o ausente"})
                elif rol_de(correo) != "ADMIN_SEDE":
                    self._json(403, {"error": "solo Operaciones (Admin) puede buscar noticias bajo demanda"})
                else:
                    self._json(200, buscar_noticias_cerca())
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
                        ip_origen=(self.headers.get("CF-Connecting-IP") or (self.headers.get("X-Forwarded-For") or "").split(",")[0].strip() or (self.client_address[0] if self.client_address else None)),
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
