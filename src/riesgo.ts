// Motor de riesgo: convierte el pronóstico en un nivel (verde, amarillo, rojo)
// comparándolo con los umbrales configurados para la sede.

export type Nivel = 'verde' | 'amarillo' | 'rojo';

export interface Umbral {
  variable: string;
  descripcion: string;
  amarillo: number;
  rojo: number;
}

export interface Pronostico {
  horas: string[];          // fechas/horas ISO
  lluvia: number[];         // mm por hora
  viento: number[];         // ráfaga km/h por hora
}

export interface Resultado {
  nivel: Nivel;
  lluvia_24h: number;
  lluvia_hora: number;
  viento: number;
  motivo: string;
  hora_pico: string | null;
}

const ORDEN: Record<Nivel, number> = { verde: 0, amarillo: 1, rojo: 2 };

function nivelDe(valor: number, u: Umbral | undefined): Nivel {
  if (!u) return 'verde';
  if (valor >= u.rojo) return 'rojo';
  if (valor >= u.amarillo) return 'amarillo';
  return 'verde';
}

/** Mayor lluvia acumulada en cualquier ventana de 24 horas del pronóstico. */
export function maxLluvia24h(lluvia: number[]): number {
  let max = 0;
  for (let i = 0; i < lluvia.length; i++) {
    let suma = 0;
    for (let j = i; j < Math.min(i + 24, lluvia.length); j++) suma += lluvia[j] || 0;
    if (suma > max) max = suma;
  }
  return Math.round(max * 10) / 10;
}

export function evaluar(p: Pronostico, umbrales: Umbral[]): Resultado {
  const u = Object.fromEntries(umbrales.map((x) => [x.variable, x]));
  const lluvia_24h = maxLluvia24h(p.lluvia);
  const lluvia_hora = Math.max(0, ...p.lluvia.map((x) => x || 0));
  const viento = Math.max(0, ...p.viento.map((x) => x || 0));
  const idxPico = p.lluvia.indexOf(lluvia_hora);
  const hora_pico = lluvia_hora > 0 && idxPico >= 0 ? p.horas[idxPico] : null;

  const partes: { nivel: Nivel; texto: string }[] = [
    { nivel: nivelDe(lluvia_24h, u.lluvia_24h), texto: `${lluvia_24h} mm de lluvia en 24 h (umbral rojo: ${u.lluvia_24h?.rojo} mm)` },
    { nivel: nivelDe(lluvia_hora, u.lluvia_hora), texto: `${lluvia_hora} mm en una hora (umbral rojo: ${u.lluvia_hora?.rojo} mm)` },
    { nivel: nivelDe(viento, u.viento), texto: `ráfagas de ${viento} km/h (umbral rojo: ${u.viento?.rojo} km/h)` },
  ];

  let nivel: Nivel = 'verde';
  for (const parte of partes) if (ORDEN[parte.nivel] > ORDEN[nivel]) nivel = parte.nivel;

  const activos = partes.filter((x) => x.nivel !== 'verde').map((x) => x.texto);
  const motivo = activos.length
    ? `Se pronostican ${activos.join('; ')}.`
    : `Sin riesgo: máximo ${lluvia_24h} mm en 24 h y ráfagas de ${viento} km/h.`;

  return { nivel, lluvia_24h, lluvia_hora, viento, motivo, hora_pico };
}

/** Recomendación que el sistema propone al Administrador de Sede según el nivel. */
export function recomendar(r: Resultado, sede: string): { accion: string; mensaje: string } | null {
  if (r.nivel === 'rojo') {
    return {
      accion: 'clases_online',
      mensaje: `${sede}: por riesgo climático alto, las clases presenciales pasan a modalidad online. ${r.motivo} Sigue las instrucciones de tus docentes.`,
    };
  }
  if (r.nivel === 'amarillo') {
    return {
      accion: 'aviso_preventivo',
      mensaje: `${sede}: se mantienen las clases presenciales, pero se esperan condiciones climáticas adversas. ${r.motivo} Planifica tu traslado con tiempo.`,
    };
  }
  return null;
}

/** Escenarios para el simulacro (entorno de pruebas). */
export function pronosticoSimulado(escenario: string): Pronostico {
  const horas: string[] = [];
  const base = new Date();
  for (let i = 0; i < 48; i++) horas.push(new Date(base.getTime() + i * 3600_000).toISOString().slice(0, 13) + ':00');
  const lluvia = horas.map(() => 0);
  const viento = horas.map(() => 15);
  if (escenario === 'tormenta') {
    for (let i = 10; i < 22; i++) lluvia[i] = i >= 14 && i <= 16 ? 9 : 2.5; // ~50 mm, pico 9 mm/h
    for (let i = 10; i < 22; i++) viento[i] = 75;
  } else if (escenario === 'lluvia') {
    for (let i = 12; i < 24; i++) lluvia[i] = 1.2; // ~14 mm
    for (let i = 12; i < 24; i++) viento[i] = 40;
  }
  return { horas, lluvia, viento };
}
