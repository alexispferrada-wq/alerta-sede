/**
 * ============================================================================
 * PROYECTO ALERTA SEDE — INACAP SEDE MAIPÚ (TIHV43 - UNIDAD 2)
 * MÓDULO: Implementación de Referencia de los 5 Microservicios Desacoplados
 * MS-01 Auth/RBAC | MS-02 Ingesta | MS-03 Doble Botón | MS-04 Push | MS-05 Reportes
 * ============================================================================
 */

import crypto from 'node:crypto';
import {
  authorizeRBAC,
  enforceFourEyesRule,
  sanitizeText,
  sha256Hex,
  stripExifMetadata,
  validateMaipuGeofence,
} from '../security/secureCoding.mjs';

export const WEATHER_THRESHOLD_MM_H = 5.0; // Umbral oficial U1 (OE 2)

// MS-02: Microservicio de Ingesta Multi-Riesgo (5 Pilares)
export function ingestExternalRiskSignal(db, { sedeId, fuente, rawPayload }) {
  // 1. Almacenar payload crudo en colección NoSQL Documental (esquema flexible)
  const doc = db.putNoSQLDocument(`ingesta_${fuente.toLowerCase()}`, {
    sedeId,
    fuente,
    payload: rawPayload,
  });

  // 2. Evaluar umbral multi-riesgo
  const lluviaMmH = Number(rawPayload?.precipitation_mm_h ?? 0);
  const metroCerrado = Boolean(rawPayload?.metro_bueras_cerrado);
  const alertaSenapred = Boolean(rawPayload?.senapred_alerta_roja);

  let severidad = 'VERDE_NORMAL';
  let triggerPreAlerta = false;
  if (lluviaMmH > WEATHER_THRESHOLD_MM_H || metroCerrado || alertaSenapred) {
    severidad = lluviaMmH >= 12.0 || alertaSenapred ? 'ROJA_EMERGENCIA' : 'AMARILLA_PRECAUCION';
    triggerPreAlerta = true;
  }

  // 3. Actualizar caché rápida KV (Redis) del semáforo perimetral
  db.setCacheKV(`semaforo:${sedeId}`, {
    severidad,
    lluviaMmH,
    metroCerrado,
    alertaSenapred,
    updatedAt: new Date().toISOString(),
  }, 300);

  let alertaId = null;
  if (triggerPreAlerta) {
    alertaId = `ALT-${crypto.randomBytes(4).toString('hex').toUpperCase()}`;
    db.sql.prepare(`
      INSERT INTO alertas (
        id_alerta, id_sede, titulo, mensaje_oficial, severidad, estado,
        tipo_contingencia, medida_academica, payload_nosql_ref, fecha_deteccion
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `).run(
      alertaId,
      sedeId,
      `Prealerta automática: ${fuente} (${lluviaMmH} mm/h)`,
      'Contingencia perimetral detectada en Sede Maipú. Pendiente revisión de Operaciones.',
      severidad,
      'INGESTADA_AUTO',
      metroCerrado ? 'CORTE_METRO' : 'LLUVIA_ANEGAMIENTO',
      'MONITOREO_PREVENTIVO',
      doc._id,
      new Date().toISOString()
    );
    db.appendAuditLog({ actorId: null, modulo: 'MS-02-INGESTA', accion: 'PREALERTA_AUTO', recursoId: alertaId });
  }

  return { nosqlDocId: doc._id, severidad, triggerPreAlerta, alertaId };
}

// MS-03 (Paso 1): Microservicio Escalamiento — 1.° Botón (Operaciones Sede)
export function executeButton1Operaciones(db, { token, alertaId, medidaAcademica, mensajeOficial }) {
  const claims = authorizeRBAC(token, 'EJECUTAR_BOTON_1');
  const cleanMsg = sanitizeText(mensajeOficial, { fieldName: 'mensajeOficial', maxLength: 500 });
  const now = new Date().toISOString();
  const hashFirma1 = sha256Hex({ alertaId, operador: claims.sub, medidaAcademica, now });

  db.sql.prepare(`
    UPDATE alertas SET estado = 'PENDIENTE_VISACION_VICERRECTOR', medida_academica = ?, mensaje_oficial = ?
    WHERE id_alerta = ?
  `).run(medidaAcademica, cleanMsg, alertaId);

  db.sql.prepare(`
    INSERT INTO doble_boton_autorizaciones (
      id_autorizacion, id_alerta, id_operador_boton_1, fecha_boton_1, hash_firma_boton_1
    ) VALUES (?, ?, ?, ?, ?)
  `).run(crypto.randomUUID(), alertaId, claims.sub, now, hashFirma1);

  const audit = db.appendAuditLog({
    actorId: claims.sub,
    modulo: 'MS-03-ESCALAMIENTO',
    accion: 'BOTON_1_OPERACIONES',
    recursoId: alertaId,
  });

  return { alertaId, estado: 'PENDIENTE_VISACION_VICERRECTOR', hashFirma1, auditHash: audit.hashRegistro };
}

// MS-03 (Paso 2) + MS-04: 2.° Botón (Vicerrector FaceID) + Difusión Masiva Push
export function executeButton2VicerrectorAndBroadcast(db, {
  token,
  alertaId,
  biometricVerified,
  totalRecipients = 4302,
}) {
  const claims = authorizeRBAC(token, 'EJECUTAR_BOTON_2_BIOMETRICO');
  const authRow = db.sql
    .prepare('SELECT id_operador_boton_1 FROM doble_boton_autorizaciones WHERE id_alerta = ?')
    .get(alertaId);

  enforceFourEyesRule({
    operadorId: authRow?.id_operador_boton_1,
    directivoId: claims.sub,
    biometricVerified,
  });

  const now = new Date().toISOString();
  const hashFirma2 = sha256Hex({ alertaId, directivo: claims.sub, biometricVerified, now });

  db.sql.prepare(`
    UPDATE doble_boton_autorizaciones
    SET id_directivo_boton_2 = ?, fecha_boton_2 = ?, hash_firma_boton_2 = ?,
        validacion_biometrica = 1, cuatro_ojos_cumplido = 1
    WHERE id_alerta = ?
  `).run(claims.sub, now, hashFirma2, alertaId);

  db.sql.prepare(`
    UPDATE alertas SET estado = 'DIFUNDIDA_MASIVA', fecha_publicacion = ? WHERE id_alerta = ?
  `).run(now, alertaId);

  // MS-04: Simulación de despacho en lotes concurrentes de 500 tokens FCM v1 + MS Teams
  const t0 = performance.now();
  const batchSize = 500;
  const batches = Math.ceil(totalRecipients / batchSize);
  let delivered = 0;
  for (let b = 0; b < batches; b++) {
    const count = Math.min(batchSize, totalRecipients - delivered);
    // Serialización real de payload JSON por lote de 500 destinatarios (FCM multicast)
    const multicastPayload = JSON.stringify({
      alertaId,
      priority: 'HIGH',
      batchIndex: b + 1,
      tokens: Array.from({ length: count }, (_, idx) => `fcm_maipu_${b * batchSize + idx}`),
    });
    if (multicastPayload.length > 0) delivered += count;
  }
  const dispatchLatencyMs = Number((performance.now() - t0).toFixed(2));

  const audit = db.appendAuditLog({
    actorId: claims.sub,
    modulo: 'MS-04-PUSH-FCM',
    accion: 'BOTON_2_Y_DIFUSION_MASIVA',
    recursoId: alertaId,
  });

  return {
    alertaId,
    estado: 'DIFUNDIDA_MASIVA',
    cuatroOjosCumplido: true,
    hashFirma2,
    recipientsDelivered: delivered,
    batchesProcessed: batches,
    dispatchLatencyMs,
    channels: ['FCM_PUSH', 'WEBSOCKET_HALL', 'MS_TEAMS'],
    auditHash: audit.hashRegistro,
  };
}

// MS-05: Microservicio de Reportes Colaborativos (GPS Maipú + EXIF Strip + Votación)
export function createCollaborativeReport(db, { token, sedeId, categoria, descripcion, lat, lng, imagePayload }) {
  const claims = authorizeRBAC(token, 'CREAR_REPORTE');
  const cleanDesc = sanitizeText(descripcion, { fieldName: 'descripcion', maxLength: 400 });
  const coords = validateMaipuGeofence(lat, lng);
  const cleanImage = stripExifMetadata(imagePayload);

  const reporteId = `REP-${crypto.randomBytes(4).toString('hex').toUpperCase()}`;
  const now = new Date().toISOString();

  db.sql.prepare(`
    INSERT INTO reportes_colaborativos (
      id_reporte, id_sede, id_usuario_autor, categoria, descripcion,
      url_imagen_webp, exif_depurado, latitud, longitud, votos_confirmacion, estado, fecha_creacion
    ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, 1, 'EN_VALIDACION', ?)
  `).run(
    reporteId,
    sedeId,
    claims.sub,
    categoria,
    cleanDesc,
    `https://cdn.alertasede.cl/r2/${cleanImage.filename}`,
    coords.lat,
    coords.lng,
    now
  );

  // Registro inicial en índice geoespacial NoSQL
  db.nosql.geoIndex.set(reporteId, { ...coords, categoria, estado: 'EN_VALIDACION' });
  db.appendAuditLog({ actorId: claims.sub, modulo: 'MS-05-REPORTES', accion: 'CREAR_REPORTE_EXIF_CLEAN', recursoId: reporteId });

  return { reporteId, coords, cleanImage, estado: 'EN_VALIDACION' };
}
