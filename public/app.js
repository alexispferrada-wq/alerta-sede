// Alerta Sede — PWA (vistas por rol: comunidad, Administrador de Sede, Administrador TI)
const $ = (s) => document.querySelector(s);
const NIVEL_TEXTO = { verde: 'Normal', amarillo: 'Precaución', rojo: 'Riesgo alto' };
const TIPO_TEXTO = { calle_inundada: 'Calle inundada', acceso_cortado: 'Acceso cortado', sin_locomocion: 'Sin locomoción', corte_luz: 'Corte de luz', otro: 'Otro' };

let token = leer('as_token');
let usuario = JSON.parse(leer('as_usuario') || 'null');
let ultimoAvisoVisto = Number(leer('as_ultimo_aviso') || 0);
let fotoDataUrl = null;
let fotoFechaCaptura = null;

function leer(k) { try { return localStorage.getItem(k); } catch { return null; } }
function guardar(k, v) { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch {} }

function hora(utc) {
  if (!utc) return '';
  const d = new Date(utc.replace(' ', 'T') + 'Z');
  return d.toLocaleString('es-CL', { timeZone: 'America/Santiago', dateStyle: 'short', timeStyle: 'short' });
}
function esc(t) { return String(t ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
function toast(msg) { const t = $('#toast'); t.textContent = msg; t.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => (t.hidden = true), 4500); }

async function api(ruta, opciones = {}) {
  const r = await fetch(ruta, {
    ...opciones,
    headers: { 'content-type': 'application/json', ...(token ? { authorization: 'Bearer ' + token } : {}) },
    body: opciones.body ? JSON.stringify(opciones.body) : undefined,
  });
  const datos = await r.json().catch(() => ({}));
  if (r.status === 401 && token) { salir(); }
  if (!r.ok) throw new Error(datos.error || 'Error ' + r.status);
  return datos;
}

// ---------- Estado público ----------
async function cargarEstado() {
  try {
    const d = await api('/api/estado');
    guardar('as_estado', JSON.stringify(d)); // modo sin conexión: último estado guardado
    pintarEstado(d);
  } catch {
    const guardado = JSON.parse(leer('as_estado') || 'null');
    if (guardado) { pintarEstado(guardado); $('#estado-hora').textContent += ' · Sin conexión: mostrando la última información guardada'; }
  }
}
function pintarEstado(d) {
  $('#sede-nombre').textContent = d.sede;
  const ev = d.evaluacion;
  const caja = $('#estado');
  caja.className = 'tarjeta estado nivel-' + (ev ? ev.nivel : 'verde');
  $('#estado-nivel').textContent = ev ? NIVEL_TEXTO[ev.nivel] : 'Sin datos aún';
  $('#estado-motivo').textContent = ev ? ev.motivo : 'Todavía no hay evaluaciones. Se calcula cada hora.';
  $('#estado-hora').textContent = ev ? 'Actualizado: ' + hora(ev.creado) : '';
  $('#estado-origen').textContent = ev ? (ev.origen === 'simulacro' ? 'Simulacro' : ev.origen === 'respaldo' ? 'Respaldo' : 'Open-Meteo') : '';
  const a = d.ultimo_aviso;
  const box = $('#ultimo-aviso');
  if (a) {
    box.hidden = false;
    box.innerHTML = `<span class="chip">Último aviso oficial · ${hora(a.enviado)}</span><h2 style="margin-top:8px">${esc(a.titulo)}</h2><p>${esc(a.mensaje)}</p>`;
  } else box.hidden = true;
}

// ---------- Sesión ----------
function mostrarVistas() {
  const rol = usuario?.rol;
  $('#vista-ingreso').hidden = !!rol;
  $('#sesion').hidden = !rol;
  $('#usuario-nombre').textContent = (usuario?.nombre || '').replace(' (prueba)', '');
  $('#vista-comunidad').hidden = rol !== 'comunidad';
  $('#vista-admin-sede').hidden = rol !== 'admin_sede';
  $('#vista-admin-ti').hidden = rol !== 'admin_ti';
  $('#vista-pruebas').hidden = !(rol === 'admin_sede' || rol === 'admin_ti');
  refrescar();
}
function entrar(d) {
  token = d.token; usuario = d.usuario;
  guardar('as_token', token); guardar('as_usuario', JSON.stringify(usuario));
  mostrarVistas();
}
function salir() {
  token = null; usuario = null; guardar('as_token', null); guardar('as_usuario', null);
  mostrarVistas();
}

$('#form-login').addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  $('#login-error').hidden = true;
  try { entrar(await api('/api/login', { method: 'POST', body: { correo: f.get('correo'), codigo: f.get('codigo') } })); }
  catch (err) { $('#login-error').textContent = err.message; $('#login-error').hidden = false; }
});
document.querySelectorAll('[data-demo]').forEach((b) => b.addEventListener('click', async () => {
  const [correo, codigo] = b.dataset.demo.split('|');
  entrar(await api('/api/login', { method: 'POST', body: { correo, codigo } }));
}));
$('#form-registro').addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  const msg = $('#registro-msg');
  try {
    const d = await api('/api/registro', { method: 'POST', body: { nombre: f.get('nombre'), correo: f.get('correo') } });
    alertaCodigo(d.codigo);
    entrar(d);
  } catch (err) { msg.textContent = err.message; msg.hidden = false; }
});
function alertaCodigo(c) { toast('Tu código de acceso es ' + c + '. Guárdalo para volver a entrar.'); }
$('#btn-salir').addEventListener('click', salir);

// ---------- Comunidad: bandeja (simulador App INACAP) ----------
async function cargarAvisos() {
  const lista = await api('/api/avisos');
  $('#lista-avisos').innerHTML = lista.length
    ? lista.map((a) => `<li><span class="punto ${a.nivel}"></span><strong>${esc(a.titulo)}</strong>${esc(a.mensaje)}<p class="nota">${hora(a.enviado)} · canal: ${esc(a.canal)}</p></li>`).join('')
    : '<li class="vacio">No hay avisos. Si la sede envía uno, aparecerá aquí y como notificación.</li>';
  const nuevo = lista[0];
  if (nuevo && nuevo.id > ultimoAvisoVisto) {
    if (ultimoAvisoVisto > 0 || lista.length === 1) notificar(nuevo);
    ultimoAvisoVisto = nuevo.id; guardar('as_ultimo_aviso', String(nuevo.id));
  }
}
async function notificar(a) {
  toast('Nuevo aviso: ' + a.titulo);
  if ('Notification' in window && Notification.permission === 'granted') {
    const reg = await navigator.serviceWorker?.getRegistration();
    const opciones = { body: a.mensaje, icon: '/icon-192.png', badge: '/icon-192.png', tag: 'aviso-' + a.id };
    if (reg) reg.showNotification(a.titulo, opciones); else new Notification(a.titulo, opciones);
  }
}
$('#btn-notif').addEventListener('click', async () => {
  if (!('Notification' in window)) return toast('Este navegador no soporta notificaciones. En iPhone, instala la app en la pantalla de inicio.');
  const p = await Notification.requestPermission();
  toast(p === 'granted' ? 'Notificaciones activadas' : 'No se activaron las notificaciones');
});

$('#input-foto').addEventListener('change', async (e) => {
  const archivo = e.target.files[0];
  if (!archivo) return;
  fotoFechaCaptura = archivo.lastModified || Date.now();
  fotoDataUrl = await comprimir(archivo, 1024, 0.6);
  const img = $('#vista-foto'); img.src = fotoDataUrl; img.hidden = false;
  toast('Foto lista. Fecha de captura registrada: ' + hora(new Date(fotoFechaCaptura).toISOString()));
});
function comprimir(archivo, maxLado, calidad) {
  return new Promise((ok) => {
    const img = new Image();
    img.onload = () => {
      const k = Math.min(1, maxLado / Math.max(img.width, img.height));
      const c = document.createElement('canvas');
      c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
      c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
      ok(c.toDataURL('image/jpeg', calidad)); // al redibujar se eliminan los metadatos (incluida la ubicación GPS)
    };
    img.src = URL.createObjectURL(archivo);
  });
}
$('#form-reporte').addEventListener('submit', async (e) => {
  e.preventDefault();
  const f = new FormData(e.target);
  const msg = $('#reporte-msg');
  msg.textContent = 'Analizando reporte con Inteligencia Artificial...'; msg.hidden = false;
  try {
    const d = await api('/api/reportes', {
      method: 'POST',
      body: {
        tipo: f.get('tipo'),
        descripcion: f.get('descripcion'),
        foto: fotoDataUrl,
        fecha_captura: fotoFechaCaptura,
        consentimiento: !!f.get('consentimiento')
      }
    });
    e.target.reset(); fotoDataUrl = null; fotoFechaCaptura = null; $('#vista-foto').hidden = true;
    const v = d.validacion_ia;
    msg.innerHTML = `<strong>✓ Reporte verificado por IA (${v ? v.confianza : 90}% certeza):</strong> ${esc(v ? v.veredicto : 'Enviado con éxito.')}`;
  } catch (err) { msg.textContent = err.message; msg.hidden = false; }
});

// ---------- Administrador de Sede ----------
async function cargarRecomendacion() {
  const lista = await api('/api/recomendaciones');
  const r = lista.find((x) => x.estado === 'pendiente');
  const caja = $('#recomendacion');
  if (!r) {
    const ultima = lista[0];
    caja.innerHTML = `<p class="vacio">No hay recomendaciones pendientes.</p>` +
      (ultima ? `<p class="nota">Última: ${ultima.estado} el ${hora(ultima.decidido)}${ultima.motivo_descarte ? ' · motivo: ' + esc(ultima.motivo_descarte) : ''}</p>` : '');
    return;
  }
  caja.innerHTML = `
    <p><span class="punto ${r.nivel}"></span><strong>Nivel ${NIVEL_TEXTO[r.nivel]}</strong> · ${r.accion === 'clases_online' ? 'Se recomienda pasar a clases online' : 'Se recomienda enviar aviso preventivo'}</p>
    <div class="tarjeta-ia">
      <div class="tarjeta-ia-cabecera">
        <span class="tarjeta-ia-titulo">🧠 Razonamiento del Asistente IA</span>
        <span class="tarjeta-ia-chip">${esc(r.ponderacion_terreno || '50% Clima / 50% Terreno')}</span>
      </div>
      <p class="tarjeta-ia-cuerpo">${esc(r.razonamiento_ia || r.motivo)}</p>
    </div>
    <p class="nota">Fuente técnica: ${esc(r.motivo)} (${esc(r.origen)})</p>
    <label>Mensaje que recibirá la comunidad<textarea id="txt-mensaje">${esc(r.mensaje)}</textarea></label>
    <div class="acciones">
      <button id="btn-aprobar" class="btn">Aprobar y enviar</button>
      <button id="btn-descartar" class="btn-peligro">Descartar</button>
    </div>`;
  $('#btn-aprobar').onclick = async (ev) => {
    const b = ev.target;
    if (b.dataset.confirmar !== '1') { b.dataset.confirmar = '1'; b.textContent = 'Confirmar envío'; return; } // 2.º clic
    b.disabled = true;
    try { await api(`/api/recomendaciones/${r.id}/aprobar`, { method: 'POST', body: { mensaje: $('#txt-mensaje').value } }); toast('Aviso enviado a la comunidad'); refrescar(); }
    catch (err) { toast(err.message); b.disabled = false; }
  };
  $('#btn-descartar').onclick = async () => {
    const motivo = prompt('¿Por qué descartas la recomendación?');
    if (!motivo) return;
    try { await api(`/api/recomendaciones/${r.id}/descartar`, { method: 'POST', body: { motivo } }); toast('Recomendación descartada'); refrescar(); }
    catch (err) { toast(err.message); }
  };
}
async function cargarReportes() {
  const lista = await api('/api/reportes');
  $('#lista-reportes').innerHTML = lista.length
    ? lista.map((r) => `
      <li>
        <strong>${TIPO_TEXTO[r.tipo] || r.tipo}</strong>
        ${esc(r.descripcion)}
        <div class="insignia-ia ${r.valido_ia ? '' : 'alerta'}">🤖 IA (${r.confianza_ia || 90}% certeza): ${esc(r.analisis_ia || 'Verificado')}</div>
        <p class="nota">${esc(r.nombre)} · enviado: ${hora(r.creado)}${r.fecha_captura ? ' · captura: ' + hora(r.fecha_captura) : ''}</p>
        ${r.foto ? `<img src="${r.foto}" alt="Foto del reporte" loading="lazy">` : ''}
      </li>`).join('')
    : '<li class="vacio">Sin reportes.</li>';
}

// ---------- Administrador TI ----------
async function cargarUmbrales() {
  const lista = await api('/api/umbrales');
  const f = $('#form-umbrales');
  f.innerHTML = lista.map((u) => `
    <fieldset style="border:1px solid var(--borde);border-radius:10px;padding:10px">
      <legend>${esc(u.descripcion)}</legend>
      <div class="acciones">
        <label>Amarillo<input type="number" step="0.5" min="0" name="${u.variable}.amarillo" value="${u.amarillo}"></label>
        <label>Rojo<input type="number" step="0.5" min="0" name="${u.variable}.rojo" value="${u.rojo}"></label>
      </div>
    </fieldset>`).join('') + '<button class="btn">Guardar umbrales</button>';
  f.onsubmit = async (e) => {
    e.preventDefault();
    const datos = new FormData(f);
    const umbrales = lista.map((u) => ({ variable: u.variable, amarillo: datos.get(u.variable + '.amarillo'), rojo: datos.get(u.variable + '.rojo') }));
    const msg = $('#umbrales-msg');
    try { await api('/api/umbrales', { method: 'PUT', body: { umbrales } }); msg.textContent = 'Umbrales guardados. Se aplican en el próximo cálculo.'; }
    catch (err) { msg.textContent = err.message; }
    msg.hidden = false;
  };
}

// ---------- Pruebas ----------
document.querySelectorAll('[data-simulacro]').forEach((b) => b.addEventListener('click', async () => {
  const d = await api('/api/simulacro', { method: 'POST', body: { escenario: b.dataset.simulacro } });
  $('#pruebas-msg').textContent = `Simulacro "${b.dataset.simulacro}": nivel ${NIVEL_TEXTO[d.nivel]}. ${d.recomendacion_id ? 'Se generó una recomendación para el Administrador de Sede.' : 'Sin recomendación.'}`;
  $('#pruebas-msg').hidden = false; refrescar();
}));
$('#btn-evaluar').addEventListener('click', async () => {
  const d = await api('/api/evaluar', { method: 'POST' });
  $('#pruebas-msg').textContent = `Pronóstico ${d.fuente_ok ? 'real' : 'de respaldo'}: nivel ${NIVEL_TEXTO[d.nivel]}. ${d.motivo}`;
  $('#pruebas-msg').hidden = false; refrescar();
});
async function cargarHistorial() {
  const lista = await api('/api/historial');
  $('#lista-historial').innerHTML = lista.map((h) => `<li>${hora(h.creado)} · <b>${esc(h.accion)}</b> · ${esc(h.nombre || 'Sistema')} · ${esc(h.detalle)}</li>`).join('');
}

// ---------- Ciclo ----------
async function refrescar() {
  await cargarEstado();
  if (!usuario) return;
  try {
    if (usuario.rol === 'comunidad') await cargarAvisos();
    if (usuario.rol === 'admin_sede') { await cargarRecomendacion(); await cargarReportes(); }
    if (usuario.rol === 'admin_ti') await cargarUmbrales();
    if (usuario.rol !== 'comunidad') await cargarHistorial();
  } catch (err) { console.warn(err); }
}

if ('serviceWorker' in navigator) navigator.serviceWorker.register('/sw.js').catch(() => {});
mostrarVistas();
setInterval(() => { if (usuario?.rol === 'comunidad') cargarAvisos().catch(() => {}); cargarEstado(); }, 20000);
