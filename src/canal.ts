// Canal de notificación (patrón Adaptador).
// El resto del sistema solo conoce la interfaz CanalNotificacion.
// Para pasar a la app oficial de INACAP se cambia CANAL_NOTIFICACION en wrangler.toml.

export interface Aviso {
  titulo: string;
  mensaje: string;
  nivel: string;
}

export interface CanalNotificacion {
  nombre: string;
  enviar(aviso: Aviso): Promise<{ ok: boolean; detalle: string }>;
}

/** Piloto: los avisos quedan en la bandeja del simulador (tabla avisos),
 *  que la PWA consulta y muestra como notificación en el celular. */
export class SimuladorAppInacap implements CanalNotificacion {
  nombre = 'simulador';
  async enviar(_aviso: Aviso) {
    return { ok: true, detalle: 'Aviso publicado en la bandeja del simulador' };
  }
}

/** Producción (futuro): enviaría el aviso al servicio de notificaciones de la app de INACAP.
 *  Requiere que INACAP entregue la URL del servicio y una credencial. */
export class AppInacapReal implements CanalNotificacion {
  nombre = 'inacap';
  url: string | undefined;
  token: string | undefined;
  constructor(url?: string, token?: string) {
    this.url = url;
    this.token = token;
  }
  async enviar(aviso: Aviso) {
    if (!this.url || !this.token) {
      return { ok: false, detalle: 'Falta la autorización de INACAP (URL y credencial del servicio de notificaciones)' };
    }
    const r = await fetch(this.url, {
      method: 'POST',
      headers: { 'content-type': 'application/json', authorization: `Bearer ${this.token}` },
      body: JSON.stringify(aviso),
    });
    return { ok: r.ok, detalle: `Respuesta de la app de INACAP: ${r.status}` };
  }
}

export function crearCanal(env: { CANAL_NOTIFICACION?: string; INACAP_URL?: string; INACAP_TOKEN?: string }): CanalNotificacion {
  return env.CANAL_NOTIFICACION === 'inacap'
    ? new AppInacapReal(env.INACAP_URL, env.INACAP_TOKEN)
    : new SimuladorAppInacap();
}
