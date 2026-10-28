-- Alerta Sede — esquema de base de datos (Cloudflare D1 / SQLite)
DROP TABLE IF EXISTS sesiones;
DROP TABLE IF EXISTS reportes;
DROP TABLE IF EXISTS avisos;
DROP TABLE IF EXISTS recomendaciones;
DROP TABLE IF EXISTS evaluaciones;
DROP TABLE IF EXISTS umbrales;
DROP TABLE IF EXISTS historial;
DROP TABLE IF EXISTS usuarios;

CREATE TABLE usuarios (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nombre TEXT NOT NULL,
  correo TEXT NOT NULL UNIQUE,
  codigo TEXT NOT NULL,              -- código de acceso del entorno de prueba
  rol TEXT NOT NULL CHECK (rol IN ('admin_sede','comunidad','admin_ti')),
  creado TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE sesiones (
  token TEXT PRIMARY KEY,
  usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
  expira TEXT NOT NULL
);

CREATE TABLE umbrales (
  variable TEXT PRIMARY KEY,         -- lluvia_24h (mm), lluvia_hora (mm), viento (km/h)
  descripcion TEXT NOT NULL,
  amarillo REAL NOT NULL,
  rojo REAL NOT NULL,
  actualizado TEXT NOT NULL DEFAULT (datetime('now')),
  actualizado_por INTEGER REFERENCES usuarios(id)
);

CREATE TABLE evaluaciones (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  creado TEXT NOT NULL DEFAULT (datetime('now')),
  origen TEXT NOT NULL,              -- 'open-meteo', 'simulacro', 'respaldo'
  nivel TEXT NOT NULL CHECK (nivel IN ('verde','amarillo','rojo')),
  lluvia_24h REAL, lluvia_hora REAL, viento REAL,
  motivo TEXT NOT NULL,
  fuente_ok INTEGER NOT NULL DEFAULT 1,
  datos TEXT                         -- pronóstico resumido (JSON)
);

CREATE TABLE recomendaciones (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  evaluacion_id INTEGER NOT NULL REFERENCES evaluaciones(id),
  nivel TEXT NOT NULL,
  accion TEXT NOT NULL,              -- 'clases_online', 'aviso_preventivo'
  mensaje TEXT NOT NULL,
  razonamiento_ia TEXT,              -- análisis ejecutivo generado por IA
  ponderacion_terreno TEXT,          -- balance clima vs terreno (ej: "40% clima / 60% terreno")
  estado TEXT NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente','aprobada','descartada')),
  creado TEXT NOT NULL DEFAULT (datetime('now')),
  decidido TEXT,
  decidido_por INTEGER REFERENCES usuarios(id),
  motivo_descarte TEXT
);

CREATE TABLE avisos (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  recomendacion_id INTEGER REFERENCES recomendaciones(id),
  titulo TEXT NOT NULL,
  mensaje TEXT NOT NULL,
  nivel TEXT NOT NULL,
  canal TEXT NOT NULL,
  enviado TEXT NOT NULL DEFAULT (datetime('now')),
  enviado_por INTEGER REFERENCES usuarios(id)
);

CREATE TABLE reportes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
  tipo TEXT NOT NULL,
  descripcion TEXT,
  foto TEXT,                         -- imagen comprimida (data URL); se borra a los 30 días
  fecha_captura TEXT,                -- fecha/hora real en que se tomó la foto en el dispositivo
  valido_ia INTEGER NOT NULL DEFAULT 1, -- 1 si la IA corroboró que es real
  confianza_ia REAL NOT NULL DEFAULT 1.0, -- porcentaje de certeza de la IA (0 a 100)
  analisis_ia TEXT,                  -- veredicto del modelo de visión artificial
  creado TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE historial (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  creado TEXT NOT NULL DEFAULT (datetime('now')),
  usuario_id INTEGER REFERENCES usuarios(id),
  accion TEXT NOT NULL,
  detalle TEXT
);

-- Datos iniciales del entorno de prueba (usuarios ficticios)
INSERT INTO usuarios (nombre, correo, codigo, rol) VALUES
 ('Administrador de Sede (prueba)', 'admin.sede@prueba.cl', '1111', 'admin_sede'),
 ('Administrador TI (prueba)', 'admin.ti@prueba.cl', '3333', 'admin_ti'),
 ('Estudiante de prueba', 'estudiante@prueba.cl', '2222', 'comunidad'),
 ('Docente de prueba', 'docente@prueba.cl', '4444', 'comunidad');

INSERT INTO umbrales (variable, descripcion, amarillo, rojo) VALUES
 ('lluvia_24h', 'Lluvia acumulada en 24 horas (mm)', 10, 25),
 ('lluvia_hora', 'Lluvia máxima en una hora (mm)', 4, 8),
 ('viento', 'Ráfaga de viento máxima (km/h)', 50, 70);
