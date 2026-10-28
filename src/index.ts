// Alerta Sede — backend en Cloudflare Workers
// fetch(): API REST + entrega de la PWA   |   scheduled(): tarea horaria (Cron Trigger)

import { evaluar, recomendar, pronosticoSimulado, type Pronostico, type Umbral } from './riesgo.ts';
import { crearCanal } from './canal.ts';
import { validarFotoConIA, razonarRiesgoConIA, type ReporteResumen } from './ia.ts';

export interface Env {
  DB: D1Database;
  ASSETS: { fetch(req: Request): Promise<Response> };
  AI?: any; // Cloudflare Workers AI
  SEDE_NOMBRE: string;
  SEDE_LAT: string;
  SEDE_LON: string;
  CANAL_NOTIFICACION?: string;
  INACAP_URL?: string;
  INACAP_TOKEN?: string;
}

type Rol = 'admin_sede' | 'comunidad' | 'admin_ti';
interface Usuario { id: number; nombre: string; correo: string; rol: Rol }

// ---------- utilidades ----------
const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { 'content-type': 'application/json; charset=utf-8' } });
const error = (mensaje: string, status = 400) => json({ error: mensaje }, status);

async function registrar(env: Env, usuarioId: number | null, accion: string, detalle: string) {
  await env.DB.prepare('INSERT INTO historial (usuario_id, accion, detalle) VALUES (?, ?, ?)').bind(usuarioId, accion, detalle).run();
}

async function usuarioActual(req: Request, env: Env): Promise<Usuario | null> {
  const token = (req.headers.get('authorization') || '').replace('Bearer ', '').trim();
  if (!token) return null;
  return await env.DB.prepare(
    `SELECT u.id, u.nombre, u.correo, u.rol FROM sesiones s JOIN usuarios u ON u.id = s.usuario_id
     WHERE s.token = ? AND s.expira > datetime('now')`
  ).bind(token).first<Usuario>();
}

async function crearSesion(env: Env, usuarioId: number) {
  const token = crypto.randomUUID();
  await env.DB.prepare(`INSERT INTO sesiones (token, usuario_id, expira) VALUES (?, ?, datetime('now', '+7 days'))`).bind(token, usuarioId).run();
  return token;
}

// ---------- pronóstico y evaluación ----------
async function obtenerPronostico(env: Env): Promise<Pronostico> {
  const url = `https://api.open-meteo.com/v1/forecast?latitude=${env.SEDE_LAT}&longitude=${env.SEDE_LON}` +
    `&hourly=precipitation,wind_gusts_10m&forecast_hours=48&timezone=America%2FSantiago`;
  const r = await fetch(url, { signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error(`Open-Meteo respondió ${r.status}`);
  const d: any = await r.json();
  return { horas: d.hourly.time, lluvia: d.hourly.precipitation, viento: d.hourly.wind_gusts_10m };
}

export async function ejecutarEvaluacion(env: Env, origen: 'open-meteo' | 'simulacro', escenario = 'tormenta') {
  const { results: umbrales } = await env.DB.prepare('SELECT * FROM umbrales').all<Umbral>();
  let pronostico: Pronostico;
  let fuenteOk = 1;
  let origenFinal: string = origen;
  let aviso = '';

  if (origen === 'simulacro') {
    pronostico = pronosticoSimulado(escenario);
  } else {
    try {
      pronostico = await obtenerPronostico(env);
    } catch (e) {
      // Disponibilidad (RNF): si Open-Meteo falla, se usa el último pronóstico guardado
      const ultimo = await env.DB.prepare(`SELECT datos FROM evaluaciones WHERE fuente_ok = 1 AND origen = 'open-meteo' ORDER BY id DESC LIMIT 1`).first<{ datos: string }>();
      pronostico = ultimo ? JSON.parse(ultimo.datos) : { horas: [], lluvia: [], viento: [] };
      fuenteOk = 0;
      origenFinal = 'respaldo';
      aviso = 'No se pudo consultar Open-Meteo; se usa el último pronóstico guardado. ';
    }
  }

  const r = evaluar(pronostico, umbrales);
  const motivo = aviso + r.motivo;

  // Consulta de reportes recientes de la comunidad para síntesis y razonamiento con IA
  let reportesResumen: ReporteResumen[] = [];
  try {
    const { results } = await env.DB.prepare(
      `SELECT id, tipo, descripcion, foto, fecha_captura, valido_ia, confianza_ia,
       CAST((strftime('%s', 'now') - strftime('%s', creado)) / 60 AS INTEGER) as minutos_atras
       FROM reportes WHERE creado > datetime('now', '-4 hours') ORDER BY id DESC LIMIT 10`
    ).all<any>();
    reportesResumen = (results || []).map((rep) => ({
      id: rep.id,
      tipo: rep.tipo,
      descripcion: rep.descripcion,
      tieneFoto: !!rep.foto,
      confianzaIa: Number(rep.confianza_ia) || 90,
      validoIa: rep.valido_ia === 1,
      minutosAtras: Number(rep.minutos_atras) || 0,
    }));
  } catch (e) {
    console.warn('Error leyendo reportes para síntesis IA:', e);
  }

  // Síntesis multicriterio con IA: Ponderación dinámica Clima vs. Evidencia en Terreno
  const sintesisIA = razonarRiesgoConIA(r.nivel, r.motivo, reportesResumen, env.SEDE_NOMBRE);
  const nivelFinal = sintesisIA.nivelSugerido;
  const motivoExtendido = reportesResumen.length > 0
    ? `${motivo} · ${sintesisIA.analisisTerreno}`
    : motivo;

  const ev = await env.DB.prepare(
    `INSERT INTO evaluaciones (origen, nivel, lluvia_24h, lluvia_hora, viento, motivo, fuente_ok, datos)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?) RETURNING id`
  ).bind(origenFinal, nivelFinal, r.lluvia_24h, r.lluvia_hora, r.viento, motivoExtendido, fuenteOk, JSON.stringify(pronostico)).first<{ id: number }>();

  // Si hay riesgo (determinado por clima o por reportes en terreno), se crea o actualiza la recomendación
  const rec = recomendar({ ...r, nivel: nivelFinal, motivo: motivoExtendido }, env.SEDE_NOMBRE);
  let recomendacionId: number | null = null;
  const ponderacionTexto = `${sintesisIA.ponderacion.clima}% Clima / ${sintesisIA.ponderacion.terreno}% Terreno`;

  if (rec && ev) {
    const pendiente = await env.DB.prepare(`SELECT id, nivel FROM recomendaciones WHERE estado = 'pendiente' ORDER BY id DESC LIMIT 1`).first<{ id: number; nivel: string }>();
    if (pendiente) {
      await env.DB.prepare(
        `UPDATE recomendaciones SET evaluacion_id = ?, nivel = ?, accion = ?, mensaje = ?, razonamiento_ia = ?, ponderacion_terreno = ? WHERE id = ?`
      ).bind(ev.id, nivelFinal, rec.accion, rec.mensaje, sintesisIA.resumenEjecutivo, ponderacionTexto, pendiente.id).run();
      recomendacionId = pendiente.id;
    } else {
      const nueva = await env.DB.prepare(
        `INSERT INTO recomendaciones (evaluacion_id, nivel, accion, mensaje, razonamiento_ia, ponderacion_terreno)
         VALUES (?, ?, ?, ?, ?, ?) RETURNING id`
      ).bind(ev.id, nivelFinal, rec.accion, rec.mensaje, sintesisIA.resumenEjecutivo, ponderacionTexto).first<{ id: number }>();
      recomendacionId = nueva?.id ?? null;
    }
  }
  await registrar(env, null, 'evaluacion', `${origenFinal}: nivel ${nivelFinal} (IA: ${ponderacionTexto})`);
  return {
    evaluacion_id: ev?.id,
    ...r,
    nivel: nivelFinal,
    motivo: motivoExtendido,
    origen: origenFinal,
    fuente_ok: fuenteOk,
    recomendacion_id: recomendacionId,
    razonamiento_ia: sintesisIA.resumenEjecutivo,
    ponderacion: sintesisIA.ponderacion,
  };
}

// ---------- API ----------
async function api(req: Request, env: Env, url: URL): Promise<Response> {
  const ruta = url.pathname.replace(/\/+$/, '');
  const metodo = req.method;
  const cuerpo = async () => { try { return await req.json<any>(); } catch { return {}; } };

  // Público: estado actual y último aviso
  if (ruta === '/api/estado' && metodo === 'GET') {
    const ev = await env.DB.prepare('SELECT id, creado, origen, nivel, lluvia_24h, lluvia_hora, viento, motivo, fuente_ok FROM evaluaciones ORDER BY id DESC LIMIT 1').first();
    const aviso = await env.DB.prepare('SELECT id, titulo, mensaje, nivel, enviado FROM avisos ORDER BY id DESC LIMIT 1').first();
    return json({ sede: env.SEDE_NOMBRE, canal: crearCanal(env).nombre, evaluacion: ev, ultimo_aviso: aviso });
  }

  if (ruta === '/api/login' && metodo === 'POST') {
    const b = await cuerpo();
    const u = await env.DB.prepare('SELECT id, nombre, correo, rol FROM usuarios WHERE correo = ? AND codigo = ?')
      .bind(String(b.correo || '').toLowerCase().trim(), String(b.codigo || '').trim()).first<Usuario>();
    if (!u) return error('Correo o código incorrecto', 401);
    await registrar(env, u.id, 'login', u.correo);
    return json({ token: await crearSesion(env, u.id), usuario: u });
  }

  if (ruta === '/api/registro' && metodo === 'POST') {
    // Entorno de prueba: registro con correo institucional. En producción se usaría el login institucional.
    const b = await cuerpo();
    const correo = String(b.correo || '').toLowerCase().trim();
    const nombre = String(b.nombre || '').trim().slice(0, 80);
    if (!nombre || !/^[^@\s]+@(inacapmail\.cl|inacap\.cl)$/.test(correo)) return error('Usa tu nombre y un correo @inacapmail.cl o @inacap.cl');
    const existe = await env.DB.prepare('SELECT id FROM usuarios WHERE correo = ?').bind(correo).first();
    if (existe) return error('Ese correo ya está registrado; ingresa con tu código');
    const codigo = String(Math.floor(1000 + Math.random() * 9000));
    const u = await env.DB.prepare(`INSERT INTO usuarios (nombre, correo, codigo, rol) VALUES (?, ?, ?, 'comunidad') RETURNING id, nombre, correo, rol`)
      .bind(nombre, correo, codigo).first<Usuario>();
    await registrar(env, u!.id, 'registro', correo);
    return json({ token: await crearSesion(env, u!.id), usuario: u, codigo });
  }

  // Desde aquí, todo requiere sesión
  const yo = await usuarioActual(req, env);
  if (!yo) return error('Debes iniciar sesión', 401);
  const exigir = (...roles: Rol[]) => (roles.includes(yo.rol) ? null : error('No tienes permiso para esta acción', 403));

  if (ruta === '/api/yo') return json(yo);

  if (ruta === '/api/avisos' && metodo === 'GET') {
    const { results } = await env.DB.prepare('SELECT id, titulo, mensaje, nivel, canal, enviado FROM avisos ORDER BY id DESC LIMIT 30').all();
    return json(results);
  }

  if (ruta === '/api/reportes' && metodo === 'POST') {
    const b = await cuerpo();
    const tipos = ['calle_inundada', 'acceso_cortado', 'sin_locomocion', 'corte_luz', 'otro'];
    if (!tipos.includes(b.tipo)) return error('Tipo de reporte no válido');
    const foto = typeof b.foto === 'string' && b.foto.startsWith('data:image/') ? b.foto : null;
    if (foto && foto.length > 900_000) return error('La foto es demasiado grande');
    if (!b.consentimiento) return error('Debes aceptar el uso de la foto para la emergencia');

    // Validación inteligente de la foto con IA (autenticidad, coherencia temporal y gravedad)
    const validacion = await validarFotoConIA(env, {
      foto,
      tipo: b.tipo,
      descripcion: b.descripcion,
      fechaCaptura: b.fecha_captura || null,
    });

    const fechaCapturaStr = b.fecha_captura ? new Date(b.fecha_captura).toISOString() : null;

    await env.DB.prepare(
      `INSERT INTO reportes (usuario_id, tipo, descripcion, foto, fecha_captura, valido_ia, confianza_ia, analisis_ia)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`
    ).bind(
      yo.id,
      b.tipo,
      String(b.descripcion || '').slice(0, 300),
      foto,
      fechaCapturaStr,
      validacion.valido ? 1 : 0,
      validacion.confianza,
      validacion.veredicto
    ).run();

    await registrar(env, yo.id, 'reporte', `${b.tipo} (Validado IA: ${validacion.confianza}% confianza)`);

    // Si es un reporte crítico validado, actualiza la recomendación para el Administrador de Sede
    if (validacion.valido && (b.tipo === 'calle_inundada' || b.tipo === 'acceso_cortado')) {
      try {
        await ejecutarEvaluacion(env, 'open-meteo');
      } catch (err) {
        console.warn('Error al actualizar evaluación tras reporte crítico:', err);
      }
    }

    return json({ ok: true, validacion_ia: validacion });
  }

  if (ruta === '/api/reportes' && metodo === 'GET') {
    const sinPermiso = exigir('admin_sede', 'admin_ti'); if (sinPermiso) return sinPermiso;
    const { results } = await env.DB.prepare(
      `SELECT r.id, r.tipo, r.descripcion, r.foto, r.fecha_captura, r.valido_ia, r.confianza_ia, r.analisis_ia, r.creado, u.nombre
       FROM reportes r JOIN usuarios u ON u.id = r.usuario_id ORDER BY r.id DESC LIMIT 20`
    ).all();
    return json(results);
  }

  if (ruta === '/api/recomendaciones' && metodo === 'GET') {
    const sinPermiso = exigir('admin_sede', 'admin_ti'); if (sinPermiso) return sinPermiso;
    const { results } = await env.DB.prepare(
      `SELECT r.*, e.motivo, e.origen, e.lluvia_24h, e.viento FROM recomendaciones r JOIN evaluaciones e ON e.id = r.evaluacion_id
       ORDER BY r.estado = 'pendiente' DESC, r.id DESC LIMIT 10`
    ).all();
    return json(results);
  }

  const m = ruta.match(/^\/api\/recomendaciones\/(\d+)\/(aprobar|descartar)$/);
  if (m && metodo === 'POST') {
    // Solo el Administrador de Sede decide (delegado por el Vicerrector)
    const sinPermiso = exigir('admin_sede'); if (sinPermiso) return sinPermiso;
    const id = Number(m[1]);
    const rec = await env.DB.prepare(`SELECT * FROM recomendaciones WHERE id = ? AND estado = 'pendiente'`).bind(id).first<any>();
    if (!rec) return error('La recomendación no existe o ya fue decidida', 404);
    const b = await cuerpo();

    if (m[2] === 'descartar') {
      const motivo = String(b.motivo || '').trim();
      if (!motivo) return error('Indica el motivo para descartar');
      await env.DB.prepare(`UPDATE recomendaciones SET estado = 'descartada', decidido = datetime('now'), decidido_por = ?, motivo_descarte = ? WHERE id = ?`)
        .bind(yo.id, motivo.slice(0, 300), id).run();
      await registrar(env, yo.id, 'descartar', `Recomendación ${id}: ${motivo}`);
      return json({ ok: true });
    }

    const mensaje = String(b.mensaje || rec.mensaje).slice(0, 600);
    const titulo = rec.accion === 'clases_online' ? 'Clases online por riesgo climático' : 'Aviso preventivo por clima';
    const canal = crearCanal(env);
    const envio = await canal.enviar({ titulo, mensaje, nivel: rec.nivel });
    if (!envio.ok) return error(`No se pudo enviar: ${envio.detalle}`, 502);
    await env.DB.prepare(`UPDATE recomendaciones SET estado = 'aprobada', decidido = datetime('now'), decidido_por = ? WHERE id = ?`).bind(yo.id, id).run();
    const aviso = await env.DB.prepare(`INSERT INTO avisos (recomendacion_id, titulo, mensaje, nivel, canal, enviado_por) VALUES (?, ?, ?, ?, ?, ?) RETURNING id, enviado`)
      .bind(id, titulo, mensaje, rec.nivel, canal.nombre, yo.id).first();
    await registrar(env, yo.id, 'aprobar', `Recomendación ${id} enviada por ${canal.nombre}`);
    return json({ ok: true, aviso, detalle: envio.detalle });
  }

  if (ruta === '/api/umbrales' && metodo === 'GET') {
    const { results } = await env.DB.prepare('SELECT * FROM umbrales').all();
    return json(results);
  }

  if (ruta === '/api/umbrales' && metodo === 'PUT') {
    const sinPermiso = exigir('admin_ti'); if (sinPermiso) return sinPermiso;
    const b = await cuerpo();
    const lista: any[] = Array.isArray(b.umbrales) ? b.umbrales : [];
    for (const u of lista) {
      const am = Number(u.amarillo), ro = Number(u.rojo);
      if (!(am >= 0 && ro > am)) return error(`Valores inválidos en ${u.variable}: el rojo debe ser mayor que el amarillo`);
      await env.DB.prepare(`UPDATE umbrales SET amarillo = ?, rojo = ?, actualizado = datetime('now'), actualizado_por = ? WHERE variable = ?`)
        .bind(am, ro, yo.id, String(u.variable)).run();
    }
    await registrar(env, yo.id, 'umbrales', JSON.stringify(lista));
    return json({ ok: true });
  }

  if (ruta === '/api/evaluar' && metodo === 'POST') {
    const sinPermiso = exigir('admin_ti', 'admin_sede'); if (sinPermiso) return sinPermiso;
    return json(await ejecutarEvaluacion(env, 'open-meteo'));
  }

  if (ruta === '/api/simulacro' && metodo === 'POST') {
    const sinPermiso = exigir('admin_ti', 'admin_sede'); if (sinPermiso) return sinPermiso;
    const b = await cuerpo();
    const escenario = ['tormenta', 'lluvia', 'normal'].includes(b.escenario) ? b.escenario : 'tormenta';
    await registrar(env, yo.id, 'simulacro', escenario);
    return json(await ejecutarEvaluacion(env, 'simulacro', escenario));
  }

  if (ruta === '/api/historial' && metodo === 'GET') {
    const sinPermiso = exigir('admin_sede', 'admin_ti'); if (sinPermiso) return sinPermiso;
    const { results } = await env.DB.prepare(
      `SELECT h.creado, h.accion, h.detalle, u.nombre FROM historial h LEFT JOIN usuarios u ON u.id = h.usuario_id ORDER BY h.id DESC LIMIT 40`
    ).all();
    return json(results);
  }

  return error('Ruta no encontrada', 404);
}

export default {
  async fetch(req: Request, env: Env): Promise<Response> {
    const url = new URL(req.url);
    if (url.pathname.startsWith('/api/')) {
      try {
        return await api(req, env, url);
      } catch (e: any) {
        return error(`Error interno: ${e?.message || e}`, 500);
      }
    }
    return env.ASSETS.fetch(req);
  },

  // Cron Trigger: cada hora consulta el pronóstico y hace mantención
  async scheduled(_evento: unknown, env: Env): Promise<void> {
    await ejecutarEvaluacion(env, 'open-meteo');
    await env.DB.prepare(`DELETE FROM reportes WHERE creado < datetime('now', '-30 days')`).run(); // fotos: borrado a los 30 días
    await env.DB.prepare(`DELETE FROM sesiones WHERE expira < datetime('now')`).run();
  },
};
