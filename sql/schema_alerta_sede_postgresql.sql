-- =============================================================================
-- PROYECTO: ALERTA SEDE — INACAP SEDE MAIPÚ (PROYECTO INTEGRADO TIHV43)
-- AUTOR: ALEXIS PATRICIO FERRADA PÉREZ | SECCIÓN: V-FB50-N4-P14-C1 (GRUPO G08)
-- DOCENTE EVALUADOR: MANUEL ESTEBAN ROJAS VILLARROEL
-- MOTOR OBJETIVO: POSTGRESQL 16 | NORMALIZACIÓN: 3FN | ESTÁNDAR: ISO/IEC 25010
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. CATÁLOGO DE SEDES (Preparado para escalabilidad futura: 28 Sedes INACAP)
CREATE TABLE sedes (
    id_sede         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    codigo_sede     VARCHAR(20)  NOT NULL UNIQUE,
    nombre_sede     VARCHAR(120) NOT NULL,
    comuna          VARCHAR(80)  NOT NULL,
    latitud_centro  NUMERIC(10,7) NOT NULL,
    longitud_centro NUMERIC(10,7) NOT NULL,
    radio_cobertura_km NUMERIC(5,2) NOT NULL DEFAULT 3.50 CHECK (radio_cobertura_km > 0),
    activa          BOOLEAN NOT NULL DEFAULT TRUE
);

-- 2. CATÁLOGO DE ROLES RBAC (Normalización 3FN - Principio de Mínimo Privilegio)
CREATE TABLE roles (
    id_rol          SMALLSERIAL PRIMARY KEY,
    codigo_rol      VARCHAR(30)  NOT NULL UNIQUE,
    descripcion     VARCHAR(200) NOT NULL,
    nivel_privilegio SMALLINT    NOT NULL CHECK (nivel_privilegio BETWEEN 0 AND 100)
);

-- 3. USUARIOS DE LA COMUNIDAD EDUCATIVA (Identidad Institucional INACAP)
CREATE TABLE usuarios (
    id_usuario          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rut_cifrado         TEXT         NOT NULL UNIQUE, -- AES-256-GCM (Ley 19.628 / 21.719)
    rut_hash_busqueda   VARCHAR(64)  NOT NULL UNIQUE, -- HMAC-SHA256 determinístico para búsqueda segura
    nombres             VARCHAR(120) NOT NULL,
    apellidos           VARCHAR(120) NOT NULL,
    email_institucional VARCHAR(150) NOT NULL UNIQUE,
    id_rol              SMALLINT     NOT NULL REFERENCES roles(id_rol) ON DELETE RESTRICT,
    id_sede             UUID         NOT NULL REFERENCES sedes(id_sede) ON DELETE RESTRICT,
    jornada             VARCHAR(20)  NOT NULL CHECK (jornada IN ('DIURNA', 'VESPERTINA', 'AMBAS', 'ADMINISTRATIVA')),
    mfa_webauthn_activo BOOLEAN      NOT NULL DEFAULT FALSE,
    activo              BOOLEAN      NOT NULL DEFAULT TRUE,
    fecha_creacion      TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_dominio_inacap CHECK (
        email_institucional LIKE '%@inacapmail.cl' OR email_institucional LIKE '%@inacap.cl'
    )
);

CREATE INDEX idx_usuarios_sede_rol ON usuarios USING btree (id_sede, id_rol, activo);
CREATE INDEX idx_usuarios_rut_hash ON usuarios USING btree (rut_hash_busqueda);

-- 4. TOKENS DE DISPOSITIVOS MÓVILES (Firebase Cloud Messaging - FCM v1)
CREATE TABLE dispositivos_fcm (
    id_dispositivo  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_usuario      UUID         NOT NULL REFERENCES usuarios(id_usuario) ON DELETE CASCADE,
    token_fcm       VARCHAR(255) NOT NULL UNIQUE,
    plataforma      VARCHAR(15)  NOT NULL CHECK (plataforma IN ('ANDROID', 'IOS', 'WEB_PWA')),
    activo          BOOLEAN      NOT NULL DEFAULT TRUE,
    ultima_sync     TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_dispositivos_usuario_activo ON dispositivos_fcm USING btree (id_usuario) WHERE activo = TRUE;

-- 5. FUENTES EXTERNAS DE INGESTA MULTI-RIESGO (5 Pilares Perimetrales)
CREATE TABLE fuentes_externas (
    id_fuente           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    codigo_pilar        VARCHAR(30)  NOT NULL UNIQUE,
    nombre_entidad      VARCHAR(120) NOT NULL,
    endpoint_url        VARCHAR(255) NOT NULL,
    frecuencia_normal_s INTEGER      NOT NULL DEFAULT 3600 CHECK (frecuencia_normal_s >= 60),
    frecuencia_alerta_s INTEGER      NOT NULL DEFAULT 300  CHECK (frecuencia_alerta_s >= 30),
    umbral_critico_json JSONB        NOT NULL, -- Puente híbrido a datos semi-estructurados
    activa              BOOLEAN      NOT NULL DEFAULT TRUE
);

-- 6. ALERTAS INSTITUCIONALES DE SEDE
CREATE TABLE alertas (
    id_alerta             UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_sede               UUID         NOT NULL REFERENCES sedes(id_sede) ON DELETE RESTRICT,
    id_fuente_origen      UUID                  REFERENCES fuentes_externas(id_fuente) ON DELETE SET NULL,
    titulo                VARCHAR(160) NOT NULL,
    mensaje_oficial       TEXT         NOT NULL,
    severidad             VARCHAR(25)  NOT NULL CHECK (severidad IN ('VERDE_NORMAL', 'AMARILLA_PRECAUCION', 'ROJA_EMERGENCIA')),
    estado                VARCHAR(35)  NOT NULL DEFAULT 'INGESTADA_AUTO' CHECK (
        estado IN (
            'INGESTADA_AUTO',
            'PRE_ALERTA_OPERACIONES',
            'PENDIENTE_VISACION_VICERRECTOR',
            'AUTORIZADA_DESPACHO',
            'DIFUNDIDA_MASIVA',
            'RECHAZADA_DIRECCION',
            'CERRADA'
        )
    ),
    tipo_contingencia     VARCHAR(35)  NOT NULL CHECK (
        tipo_contingencia IN ('LLUVIA_ANEGAMIENTO', 'CORTE_METRO', 'PROTESTA_CORTE_VIAL', 'ACCIDENTE_TRANSITO', 'ALERTA_SENAPRED', 'COMUNITARIO')
    ),
    medida_academica      VARCHAR(45)  NOT NULL CHECK (
        medida_academica IN ('MONITOREO_PREVENTIVO', 'FLEXIBILIDAD_INGRESO', 'PASO_A_CLASES_ONLINE', 'SUSPENSION_PRESENCIAL')
    ),
    payload_nosql_ref     VARCHAR(120), -- Referencia a documento crudo en MongoDB / Redis Stream
    fecha_deteccion       TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_publicacion     TIMESTAMPTZ
);

CREATE INDEX idx_alertas_sede_estado_fecha ON alertas USING btree (id_sede, estado, fecha_deteccion DESC);
CREATE INDEX idx_alertas_severidad         ON alertas USING btree (severidad);

-- 7. DOBLE BOTÓN DE AUTORIZACIÓN (PRINCIPIO DE CUATRO OJOS / FOUR-EYES)
CREATE TABLE doble_boton_autorizaciones (
    id_autorizacion       UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_alerta             UUID        NOT NULL UNIQUE REFERENCES alertas(id_alerta) ON DELETE CASCADE,
    id_operador_boton_1   UUID        NOT NULL REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
    fecha_boton_1         TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    hash_firma_boton_1    VARCHAR(64) NOT NULL, -- SHA-256 no repudio Botón 1
    id_directivo_boton_2  UUID                 REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
    fecha_boton_2         TIMESTAMPTZ,
    hash_firma_boton_2    VARCHAR(64),          -- SHA-256 + WebAuthn/FaceID Botón 2
    validacion_biometrica BOOLEAN     NOT NULL DEFAULT FALSE,
    cuatro_ojos_cumplido  BOOLEAN     NOT NULL DEFAULT FALSE,
    motivo_rechazo        TEXT,
    CONSTRAINT chk_four_eyes_distintos CHECK (
        id_directivo_boton_2 IS NULL OR id_operador_boton_1 <> id_directivo_boton_2
    )
);

-- 8. REPORTES COLABORATIVOS DE ESTUDIANTES Y DOCENTES
CREATE TABLE reportes_colaborativos (
    id_reporte          UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_sede             UUID          NOT NULL REFERENCES sedes(id_sede) ON DELETE RESTRICT,
    id_usuario_autor    UUID          NOT NULL REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
    categoria           VARCHAR(35)   NOT NULL CHECK (
        categoria IN ('ANEGAMIENTO', 'METRO_CERRADO', 'BARRICADA_PROTESTA', 'ACCIDENTE_VESPUCIO', 'CORTE_SERVICIO')
    ),
    descripcion         VARCHAR(400)  NOT NULL,
    url_imagen_webp     VARCHAR(255), -- Almacenada en Cloudflare R2 sin metadatos EXIF
    exif_depurado       BOOLEAN       NOT NULL DEFAULT TRUE CHECK (exif_depurado = TRUE),
    latitud             NUMERIC(10,7) NOT NULL,
    longitud            NUMERIC(10,7) NOT NULL,
    votos_confirmacion  INTEGER       NOT NULL DEFAULT 1 CHECK (votos_confirmacion >= 0),
    votos_desmentido    INTEGER       NOT NULL DEFAULT 0 CHECK (votos_desmentido >= 0),
    estado              VARCHAR(30)   NOT NULL DEFAULT 'EN_VALIDACION' CHECK (
        estado IN ('EN_VALIDACION', 'VERIFICADO_COMUNIDAD', 'ESCALADO_OPERACIONES', 'DESCARTADO')
    ),
    fecha_creacion      TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_reportes_sede_estado_fecha ON reportes_colaborativos USING btree (id_sede, estado, fecha_creacion DESC);

-- 9. TELEMETRÍA DE DESPACHOS PUSH (CONTROL KPI ISO/IEC 25010 < 2.0s)
CREATE TABLE despachos_push (
    id_despacho         UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_alerta           UUID         NOT NULL REFERENCES alertas(id_alerta) ON DELETE CASCADE,
    id_dispositivo      UUID         NOT NULL REFERENCES dispositivos_fcm(id_dispositivo) ON DELETE CASCADE,
    canal               VARCHAR(20)  NOT NULL CHECK (canal IN ('FCM_PUSH', 'WEBSOCKET_HALL', 'MS_TEAMS')),
    fecha_envio         TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    latencia_ms         INTEGER      NOT NULL CHECK (latencia_ms >= 0),
    entregado_ok        BOOLEAN      NOT NULL DEFAULT TRUE
);

CREATE INDEX idx_despachos_alerta_ok ON despachos_push USING btree (id_alerta, entregado_ok);

-- 10. BITÁCORA DE AUDITORÍA INMUTABLE (LEY MARCO DE CIBERSEGURIDAD N° 21.663)
CREATE TABLE auditoria_inmutable (
    id_evento           BIGSERIAL PRIMARY KEY,
    id_usuario_actor    UUID         REFERENCES usuarios(id_usuario) ON DELETE SET NULL,
    modulo_microservicio VARCHAR(40) NOT NULL,
    accion              VARCHAR(80)  NOT NULL,
    recurso_id          VARCHAR(80)  NOT NULL,
    ip_origen_hash      VARCHAR(64)  NOT NULL,
    hash_previo         VARCHAR(64)  NOT NULL,
    hash_registro       VARCHAR(64)  NOT NULL UNIQUE, -- Cadena hash anti-manipulación
    timestamp_utc       TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_auditoria_timestamp ON auditoria_inmutable USING btree (timestamp_utc DESC);

-- =============================================================================
-- EJEMPLO FUNCIONAL DE CONSULTA INTEGRADA (< 200 ms con índices B-Tree)
-- =============================================================================
-- SELECT a.id_alerta, a.titulo, a.severidad, a.medida_academica,
--        d.fecha_boton_1, d.fecha_boton_2, d.cuatro_ojos_cumplido,
--        COUNT(p.id_despacho) AS total_despachos,
--        ROUND(AVG(p.latencia_ms), 2) AS latencia_promedio_ms
-- FROM alertas a
-- INNER JOIN doble_boton_autorizaciones d ON d.id_alerta = a.id_alerta
-- LEFT  JOIN despachos_push p             ON p.id_alerta = a.id_alerta
-- WHERE a.id_sede = (SELECT id_sede FROM sedes WHERE codigo_sede = 'MAIPU-01')
--   AND a.estado = 'DIFUNDIDA_MASIVA'
-- GROUP BY a.id_alerta, d.id_autorizacion
-- ORDER BY a.fecha_publicacion DESC
-- LIMIT 10;
