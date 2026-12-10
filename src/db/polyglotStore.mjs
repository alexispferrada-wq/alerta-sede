/**
 * ============================================================================
 * PROYECTO ALERTA SEDE — INACAP SEDE MAIPÚ (TIHV43 - UNIDAD 2)
 * MÓDULO: Persistencia Políglota (Base Estructurada SQL + No Estructurada NoSQL)
 * CRITERIOS RÚBRICA: 2.1.4.8 (Entidades/Relaciones) y 2.1.4.9 (SQL + NoSQL)
 * ============================================================================
 */

import crypto from 'node:crypto';
import { DatabaseSync } from 'node:sqlite';
import { sha256Hex } from '../security/secureCoding.mjs';

export class PolyglotDatabase {
  constructor(dbPath = ':memory:') {
    // 1. BASE DE DATOS ESTRUCTURADA (Relacional 3FN con Integridad Referencial)
    this.sql = new DatabaseSync(dbPath);
    this.sql.exec('PRAGMA foreign_keys = ON;');
    this.#initRelationalSchema();

    // 2. BASE DE DATOS NO ESTRUCTURADA (NoSQL Documental JSON + Key-Value tipo Redis)
    this.nosql = {
      documents: new Map(), // Colección documental (payloads crudos Open-Meteo, Metro, SENAPRED)
      kvCache: new Map(),   // Almacén Clave-Valor en memoria con TTL (semáforo, sesiones)
      voteSets: new Map(),  // Conjuntos de votos únicos por reporte (anti-duplicados)
      geoIndex: new Map(),  // Índice geoespacial rápido de reportes activos
    };
  }

  #initRelationalSchema() {
    this.sql.exec(`
      CREATE TABLE sedes (
        id_sede TEXT PRIMARY KEY,
        codigo_sede TEXT NOT NULL UNIQUE,
        nombre_sede TEXT NOT NULL,
        comuna TEXT NOT NULL,
        latitud_centro REAL NOT NULL,
        longitud_centro REAL NOT NULL,
        radio_cobertura_km REAL NOT NULL DEFAULT 3.5 CHECK (radio_cobertura_km > 0)
      );

      CREATE TABLE roles (
        id_rol INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_rol TEXT NOT NULL UNIQUE,
        descripcion TEXT NOT NULL,
        nivel_privilegio INTEGER NOT NULL CHECK (nivel_privilegio BETWEEN 0 AND 100)
      );

      CREATE TABLE usuarios (
        id_usuario TEXT PRIMARY KEY,
        rut_cifrado TEXT NOT NULL UNIQUE,
        rut_hash_busqueda TEXT NOT NULL UNIQUE,
        nombres TEXT NOT NULL,
        apellidos TEXT NOT NULL,
        email_institucional TEXT NOT NULL UNIQUE CHECK (
          email_institucional LIKE '%@inacapmail.cl' OR email_institucional LIKE '%@inacap.cl'
        ),
        id_rol INTEGER NOT NULL REFERENCES roles(id_rol) ON DELETE RESTRICT,
        id_sede TEXT NOT NULL REFERENCES sedes(id_sede) ON DELETE RESTRICT,
        jornada TEXT NOT NULL CHECK (jornada IN ('DIURNA', 'VESPERTINA', 'AMBAS', 'ADMINISTRATIVA')),
        mfa_webauthn_activo INTEGER NOT NULL DEFAULT 0
      );

      CREATE INDEX idx_usuarios_sede_rol ON usuarios(id_sede, id_rol);

      CREATE TABLE alertas (
        id_alerta TEXT PRIMARY KEY,
        id_sede TEXT NOT NULL REFERENCES sedes(id_sede) ON DELETE RESTRICT,
        titulo TEXT NOT NULL,
        mensaje_oficial TEXT NOT NULL,
        severidad TEXT NOT NULL CHECK (severidad IN ('VERDE_NORMAL', 'AMARILLA_PRECAUCION', 'ROJA_EMERGENCIA')),
        estado TEXT NOT NULL CHECK (estado IN (
          'INGESTADA_AUTO', 'PRE_ALERTA_OPERACIONES', 'PENDIENTE_VISACION_VICERRECTOR',
          'AUTORIZADA_DESPACHO', 'DIFUNDIDA_MASIVA', 'RECHAZADA_DIRECCION', 'CERRADA'
        )),
        tipo_contingencia TEXT NOT NULL,
        medida_academica TEXT NOT NULL,
        payload_nosql_ref TEXT,
        fecha_deteccion TEXT NOT NULL,
        fecha_publicacion TEXT
      );

      CREATE INDEX idx_alertas_sede_estado ON alertas(id_sede, estado, fecha_deteccion);

      CREATE TABLE doble_boton_autorizaciones (
        id_autorizacion TEXT PRIMARY KEY,
        id_alerta TEXT NOT NULL UNIQUE REFERENCES alertas(id_alerta) ON DELETE CASCADE,
        id_operador_boton_1 TEXT NOT NULL REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
        fecha_boton_1 TEXT NOT NULL,
        hash_firma_boton_1 TEXT NOT NULL,
        id_directivo_boton_2 TEXT REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
        fecha_boton_2 TEXT,
        hash_firma_boton_2 TEXT,
        validacion_biometrica INTEGER NOT NULL DEFAULT 0,
        cuatro_ojos_cumplido INTEGER NOT NULL DEFAULT 0,
        CHECK (id_directivo_boton_2 IS NULL OR id_operador_boton_1 <> id_directivo_boton_2)
      );

      CREATE TABLE reportes_colaborativos (
        id_reporte TEXT PRIMARY KEY,
        id_sede TEXT NOT NULL REFERENCES sedes(id_sede) ON DELETE RESTRICT,
        id_usuario_autor TEXT NOT NULL REFERENCES usuarios(id_usuario) ON DELETE RESTRICT,
        categoria TEXT NOT NULL,
        descripcion TEXT NOT NULL,
        url_imagen_webp TEXT,
        exif_depurado INTEGER NOT NULL DEFAULT 1 CHECK (exif_depurado = 1),
        latitud REAL NOT NULL,
        longitud REAL NOT NULL,
        votos_confirmacion INTEGER NOT NULL DEFAULT 1,
        estado TEXT NOT NULL DEFAULT 'EN_VALIDACION',
        fecha_creacion TEXT NOT NULL
      );

      CREATE INDEX idx_reportes_sede_estado ON reportes_colaborativos(id_sede, estado, fecha_creacion);

      CREATE TABLE auditoria_inmutable (
        id_evento INTEGER PRIMARY KEY AUTOINCREMENT,
        id_usuario_actor TEXT REFERENCES usuarios(id_usuario) ON DELETE SET NULL,
        modulo TEXT NOT NULL,
        accion TEXT NOT NULL,
        recurso_id TEXT NOT NULL,
        hash_previo TEXT NOT NULL,
        hash_registro TEXT NOT NULL UNIQUE,
        timestamp_utc TEXT NOT NULL
      );
    `);
  }

  // --- OPERACIONES NOSQL (No Estructuradas) ---
  putNoSQLDocument(collection, doc) {
    const _id = doc._id || `${collection}:${crypto.randomUUID()}`;
    const stored = { _id, _collection: collection, _ingestedAt: new Date().toISOString(), ...doc };
    this.nosql.documents.set(_id, stored);
    return stored;
  }

  getNoSQLDocument(id) {
    return this.nosql.documents.get(id) || null;
  }

  setCacheKV(key, value, ttlSeconds = 300) {
    this.nosql.kvCache.set(key, {
      value,
      expiresAt: Date.now() + ttlSeconds * 1000,
    });
  }

  getCacheKV(key) {
    const entry = this.nosql.kvCache.get(key);
    if (!entry) return null;
    if (Date.now() > entry.expiresAt) {
      this.nosql.kvCache.delete(key);
      return null;
    }
    return entry.value;
  }

  registerCommunityVote(reporteId, userId, isPositive = true) {
    if (!this.nosql.voteSets.has(reporteId)) {
      this.nosql.voteSets.set(reporteId, { favor: new Set(), contra: new Set() });
    }
    const sets = this.nosql.voteSets.get(reporteId);
    if (isPositive) {
      sets.contra.delete(userId);
      sets.favor.add(userId);
    } else {
      sets.favor.delete(userId);
      sets.contra.add(userId);
    }
    const netConfirmations = sets.favor.size - sets.contra.size;
    // Sincronización hacia BD Estructurada SQL
    const newState = netConfirmations >= 5 ? 'VERIFICADO_COMUNIDAD' : (netConfirmations <= -3 ? 'DESCARTADO' : 'EN_VALIDACION');
    this.sql
      .prepare('UPDATE reportes_colaborativos SET votos_confirmacion = ?, estado = ? WHERE id_reporte = ?')
      .run(sets.favor.size, newState, reporteId);
    return { favor: sets.favor.size, contra: sets.contra.size, estado: newState };
  }

  // --- OPERACIÓN DE AUDITORÍA INMUTABLE ENCADENADA (LEY 21.663) ---
  appendAuditLog({ actorId, modulo, accion, recursoId }) {
    const last = this.sql.prepare('SELECT hash_registro FROM auditoria_inmutable ORDER BY id_evento DESC LIMIT 1').get();
    const hashPrevio = last ? last.hash_registro : '0'.repeat(64);
    const ts = new Date().toISOString();
    const hashRegistro = sha256Hex({ actorId, modulo, accion, recursoId, hashPrevio, ts });
    this.sql
      .prepare('INSERT INTO auditoria_inmutable (id_usuario_actor, modulo, accion, recurso_id, hash_previo, hash_registro, timestamp_utc) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .run(actorId || null, modulo, accion, recursoId, hashPrevio, hashRegistro, ts);
    return { hashPrevio, hashRegistro, timestamp: ts };
  }

  // --- CONSULTA INTEGRADA POLÍGLOTA (SQL + NoSQL) ---
  getIntegratedAlertView(alertaId) {
    const row = this.sql.prepare(`
      SELECT a.*, d.id_operador_boton_1, d.fecha_boton_1, d.hash_firma_boton_1,
             d.id_directivo_boton_2, d.fecha_boton_2, d.hash_firma_boton_2,
             d.validacion_biometrica, d.cuatro_ojos_cumplido
      FROM alertas a
      LEFT JOIN doble_boton_autorizaciones d ON d.id_alerta = a.id_alerta
      WHERE a.id_alerta = ?
    `).get(alertaId);

    if (!row) return null;
    const rawTelemetry = row.payload_nosql_ref ? this.getNoSQLDocument(row.payload_nosql_ref) : null;
    const cachedSemaforo = this.getCacheKV(`semaforo:${row.id_sede}`);
    return {
      relationalRecord: row,
      nosqlRawTelemetry: rawTelemetry,
      redisSemaforoCache: cachedSemaforo,
    };
  }
}
