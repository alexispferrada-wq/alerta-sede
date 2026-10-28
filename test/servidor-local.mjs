// Emulador local mínimo para probar el Worker sin Cloudflare (solo para pruebas).
// Simula D1 con SQLite de Node y ASSETS con la carpeta public.
// Uso: node --experimental-strip-types test/servidor-local.mjs   →   http://localhost:8787
import http from 'node:http';
import { readFileSync, existsSync } from 'node:fs';
import { join, extname } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import worker from '../src/index.ts';

const raiz = new URL('..', import.meta.url).pathname;
const db = new DatabaseSync(':memory:');
db.exec(readFileSync(join(raiz, 'schema.sql'), 'utf8'));

class Sentencia {
  constructor(sql) { this.sql = sql; this.args = []; }
  bind(...args) { this.args = args.map((a) => (a === undefined ? null : a)); return this; }
  async first() { return db.prepare(this.sql).get(...this.args) ?? null; }
  async all() { return { results: db.prepare(this.sql).all(...this.args) }; }
  async run() { db.prepare(this.sql).run(...this.args); return { success: true }; }
}
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.png': 'image/png', '.webmanifest': 'application/manifest+json' };
const env = {
  DB: { prepare: (sql) => new Sentencia(sql) },
  ASSETS: {
    async fetch(req) {
      let p = new URL(req.url).pathname;
      if (p === '/') p = '/index.html';
      const f = join(raiz, 'public', p);
      if (!existsSync(f)) return new Response('No encontrado', { status: 404 });
      return new Response(readFileSync(f), { headers: { 'content-type': TIPOS[extname(f)] || 'application/octet-stream' } });
    },
  },
  SEDE_NOMBRE: 'INACAP Sede Maipú', SEDE_LAT: '-33.48043', SEDE_LON: '-70.755816', CANAL_NOTIFICACION: 'simulador',
};

http.createServer(async (req, res) => {
  const cuerpo = await new Promise((ok) => { const c = []; req.on('data', (d) => c.push(d)); req.on('end', () => ok(Buffer.concat(c))); });
  const url = 'http://localhost:8787' + req.url;
  if (req.url === '/__scheduled') { await worker.scheduled({}, env); res.end('cron ejecutado'); return; }
  const r = await worker.fetch(new Request(url, { method: req.method, headers: req.headers, body: ['GET', 'HEAD'].includes(req.method) ? undefined : cuerpo }), env);
  res.writeHead(r.status, Object.fromEntries(r.headers));
  res.end(Buffer.from(await r.arrayBuffer()));
}).listen(8787, () => console.log('Alerta Sede (emulador local) en http://localhost:8787'));
