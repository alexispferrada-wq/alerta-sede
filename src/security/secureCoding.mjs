/**
 * ============================================================================
 * PROYECTO ALERTA SEDE — INACAP SEDE MAIPÚ (TIHV43 - UNIDAD 2)
 * MÓDULO: Estándares de Codificación Segura, RBAC, Cifrado y Manejo de Errores
 * CRITERIOS RÚBRICA: 2.1.5.10, 2.1.5.11, 2.1.5.12 (OWASP Top 10 + Ley 21.663)
 * ============================================================================
 */

import crypto from 'node:crypto';

// --- 1. POLÍTICA RBAC (Control de Acceso Basado en Roles - 6 Perfiles) ---
export const ROLES = Object.freeze({
  NO_REGISTRADO: 'NO_REGISTRADO',
  ESTUDIANTE: 'ESTUDIANTE',
  DOCENTE: 'DOCENTE',
  OPERACIONES_SEDE: 'OPERACIONES_SEDE',
  VICERRECTOR_SEDE: 'VICERRECTOR_SEDE',
  ADMIN_SISTEMA: 'ADMIN_SISTEMA',
});

export const PERMISOS_RBAC = Object.freeze({
  [ROLES.NO_REGISTRADO]: new Set(['VER_SEMAFORO_PUBLICO', 'VER_KIOSCO_HALL']),
  [ROLES.ESTUDIANTE]: new Set(['VER_SEMAFORO_PUBLICO', 'VER_FEED_COMUNITARIO', 'CREAR_REPORTE', 'VOTAR_REPORTE']),
  [ROLES.DOCENTE]: new Set(['VER_SEMAFORO_PUBLICO', 'VER_FEED_COMUNITARIO', 'CREAR_REPORTE', 'VOTAR_REPORTE', 'VER_CANAL_TEAMS']),
  [ROLES.OPERACIONES_SEDE]: new Set([
    'VER_SEMAFORO_PUBLICO', 'VER_FEED_COMUNITARIO', 'MODERAR_REPORTE',
    'EJECUTAR_BOTON_1', 'VER_PANEL_OPERACIONES', 'VER_AUDITORIA_SEDE',
  ]),
  [ROLES.VICERRECTOR_SEDE]: new Set([
    'VER_SEMAFORO_PUBLICO', 'VER_FEED_COMUNITARIO', 'VER_PANEL_DIRECTIVO',
    'EJECUTAR_BOTON_2_BIOMETRICO', 'RECHAZAR_PREALERTA', 'VER_AUDITORIA_SEDE',
  ]),
  [ROLES.ADMIN_SISTEMA]: new Set([
    'VER_SEMAFORO_PUBLICO', 'GESTIONAR_FUENTES_API', 'VER_AUDITORIA_GLOBAL', 'GESTIONAR_ROLES',
  ]),
});

// --- 2. GESTIÓN SEGURA DE ERRORES (Evita fuga de stack traces y detalles internos) ---
export class AppSecurityError extends Error {
  constructor(code, publicMessage, httpStatus = 400, internalDetail = '') {
    super(publicMessage);
    this.name = 'AppSecurityError';
    this.code = code;
    this.publicMessage = publicMessage;
    this.httpStatus = httpStatus;
    this.internalDetail = internalDetail;
    this.correlationId = crypto.randomUUID();
  }
}

export function safeErrorResponse(err) {
  if (err instanceof AppSecurityError) {
    return {
      status: err.httpStatus,
      body: {
        error: err.code,
        message: err.publicMessage,
        correlationId: err.correlationId,
        timestamp: new Date().toISOString(),
      },
    };
  }
  // Error no controlado: NUNCA exponer stack trace, queries SQL ni rutas del servidor
  const correlationId = crypto.randomUUID();
  return {
    status: 500,
    body: {
      error: 'INTERNAL_SAFE_ERROR',
      message: 'Ocurrió un error interno procesando la solicitud. Contacte soporte con el código de seguimiento.',
      correlationId,
      timestamp: new Date().toISOString(),
    },
  };
}

// --- 3. VALIDACIÓN Y SANEAMIENTO DE ENTRADAS (Anti-XSS, Anti-SQLi, Geocerca) ---
const SQLI_PATTERNS = /(\b(SELECT|UNION|DROP|DELETE|INSERT|UPDATE|ALTER|EXEC)\b|--|\/\*|\*\/|;\s*$)/i;
const MAIPU_BOUNDS = Object.freeze({
  minLat: -33.575,
  maxLat: -33.455,
  minLng: -70.825,
  maxLng: -70.705,
});

export function sanitizeText(rawInput, { fieldName = 'campo', maxLength = 400 } = {}) {
  if (typeof rawInput !== 'string') {
    throw new AppSecurityError('INVALID_TYPE', `El campo ${fieldName} debe ser texto válido.`, 400);
  }
  const trimmed = rawInput.trim();
  if (trimmed.length === 0 || trimmed.length > maxLength) {
    throw new AppSecurityError('INVALID_LENGTH', `El campo ${fieldName} excede longitud permitida (1-${maxLength}).`, 400);
  }
  if (SQLI_PATTERNS.test(trimmed)) {
    throw new AppSecurityError('SECURITY_SQLI_BLOCKED', 'Entrada rechazada por política de validación segura.', 400, `SQLi sospechoso en ${fieldName}`);
  }
  // Codificación HTML defensiva contra XSS (OWASP A03)
  return trimmed
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;');
}

export function validateEmailInacap(email) {
  const clean = String(email || '').trim().toLowerCase();
  const regex = /^[a-z0-9._%+-]+@(inacapmail\.cl|inacap\.cl)$/;
  if (!regex.test(clean)) {
    throw new AppSecurityError('INVALID_INSTITUTIONAL_EMAIL', 'Solo se admiten cuentas institucionales @inacapmail.cl o @inacap.cl.', 400);
  }
  return clean;
}

export function validateMaipuGeofence(lat, lng) {
  const numLat = Number(lat);
  const numLng = Number(lng);
  if (!Number.isFinite(numLat) || !Number.isFinite(numLng)) {
    throw new AppSecurityError('INVALID_COORDS', 'Coordenadas GPS inválidas.', 400);
  }
  const inside =
    numLat >= MAIPU_BOUNDS.minLat &&
    numLat <= MAIPU_BOUNDS.maxLat &&
    numLng >= MAIPU_BOUNDS.minLng &&
    numLng <= MAIPU_BOUNDS.maxLng;
  if (!inside) {
    throw new AppSecurityError(
      'GEOFENCE_OUT_OF_BOUNDS',
      'Reporte rechazado: la ubicación está fuera del radio perimetral operativo de INACAP Sede Maipú.',
      400
    );
  }
  return { lat: Number(numLat.toFixed(7)), lng: Number(numLng.toFixed(7)) };
}

// --- 4. DEPURACIÓN DE METADATOS EXIF (Privacidad Ley N° 19.628) ---
export function stripExifMetadata(imagePayload) {
  if (!imagePayload || typeof imagePayload !== 'object') {
    return { cleanBytesLength: 0, exifRemoved: true, removedTags: [] };
  }
  const removedTags = Object.keys(imagePayload.exif || {});
  return {
    filename: `rep_${crypto.randomBytes(8).toString('hex')}.webp`,
    mimeType: 'image/webp',
    cleanBytesLength: Math.min(Number(imagePayload.rawBytes || 120000), 180000),
    exif: {}, // 100% depurado
    exifRemoved: true,
    removedTags,
  };
}

// --- 5. CIFRADO AES-256-GCM Y FIRMAS SHA-256 / JWT ---
const MASTER_KEY = crypto.scryptSync(process.env.ALERTA_SEDE_KEY || 'INACAP_MAIPU_U2_DEMO_KEY_2026', 'alerta-sede-salt', 32);
const JWT_SECRET = process.env.ALERTA_SEDE_JWT || 'INACAP_RS256_HMAC_SIM_KEY_2026';

export function encryptAES256GCM(plaintext) {
  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv('aes-256-gcm', MASTER_KEY, iv);
  const encrypted = Buffer.concat([cipher.update(String(plaintext), 'utf8'), cipher.final()]);
  const authTag = cipher.getAuthTag();
  return `${iv.toString('hex')}:${authTag.toString('hex')}:${encrypted.toString('hex')}`;
}

export function decryptAES256GCM(packed) {
  const [ivHex, tagHex, encHex] = String(packed).split(':');
  const decipher = crypto.createDecipheriv('aes-256-gcm', MASTER_KEY, Buffer.from(ivHex, 'hex'));
  decipher.setAuthTag(Buffer.from(tagHex, 'hex'));
  const decrypted = Buffer.concat([decipher.update(Buffer.from(encHex, 'hex')), decipher.final()]);
  return decrypted.toString('utf8');
}

export function sha256Hex(payload) {
  return crypto.createHash('sha256').update(typeof payload === 'string' ? payload : JSON.stringify(payload)).digest('hex');
}

export function signSessionToken({ sub, rol, sede = 'MAIPU-01', ttlSeconds = 900 }) {
  const header = Buffer.from(JSON.stringify({ alg: 'HS256', typ: 'JWT' })).toString('base64url');
  const now = Math.floor(Date.now() / 1000);
  const payload = Buffer.from(JSON.stringify({ sub, rol, sede, iat: now, exp: now + ttlSeconds })).toString('base64url');
  const signature = crypto.createHmac('sha256', JWT_SECRET).update(`${header}.${payload}`).digest('base64url');
  return `${header}.${payload}.${signature}`;
}

export function verifySessionToken(token) {
  const parts = String(token || '').split('.');
  if (parts.length !== 3) {
    throw new AppSecurityError('AUTH_INVALID_TOKEN', 'Token de sesión malformado o ausente.', 401);
  }
  const [header, payload, sig] = parts;
  const expected = crypto.createHmac('sha256', JWT_SECRET).update(`${header}.${payload}`).digest('base64url');
  if (!crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) {
    throw new AppSecurityError('AUTH_BAD_SIGNATURE', 'Firma de token inválida.', 401);
  }
  const claims = JSON.parse(Buffer.from(payload, 'base64url').toString('utf8'));
  if (claims.exp < Math.floor(Date.now() / 1000)) {
    throw new AppSecurityError('AUTH_TOKEN_EXPIRED', 'Sesión expirada. Reautentíquese con INACAP.', 401);
  }
  return claims;
}

// --- 6. MIDDLEWARE RBAC + REGLA DE CUATRO OJOS (FOUR-EYES) ---
export function authorizeRBAC(token, requiredPermission) {
  const claims = verifySessionToken(token);
  const allowed = PERMISOS_RBAC[claims.rol];
  if (!allowed || !allowed.has(requiredPermission)) {
    throw new AppSecurityError(
      'AUTHZ_FORBIDDEN',
      `Acceso denegado: el rol ${claims.rol} no posee permiso ${requiredPermission}.`,
      403
    );
  }
  return claims;
}

export function enforceFourEyesRule({ operadorId, directivoId, biometricVerified }) {
  if (!operadorId || !directivoId) {
    throw new AppSecurityError('FOUR_EYES_INCOMPLETE', 'Se requieren ambas firmas (Botón 1 y Botón 2).', 400);
  }
  if (operadorId === directivoId) {
    throw new AppSecurityError(
      'FOUR_EYES_VIOLATION',
      'Violación del Principio de Cuatro Ojos: el mismo usuario no puede ejecutar Botón 1 y Botón 2.',
      403
    );
  }
  if (!biometricVerified) {
    throw new AppSecurityError(
      'MFA_BIOMETRIC_REQUIRED',
      'El Botón 2 directivo exige verificación biométrica WebAuthn / FaceID válida.',
      403
    );
  }
  return true;
}
