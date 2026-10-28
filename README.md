# Alerta Sede · Prototipo (entorno de prueba)

Avisos por emergencias climáticas para **INACAP Sede Maipú**. Proyecto Integrado (TIHV43).

## Qué hace

1. **Cada hora** (Cron Trigger) consulta el pronóstico de Open-Meteo para las coordenadas de la sede.
2. Calcula el **nivel de riesgo** (verde, amarillo o rojo) comparando con los umbrales de Maipú.
3. Si hay riesgo, crea una **recomendación** para el **Administrador de Sede** (decisión delegada por el Vicerrector).
4. El Administrador de Sede **aprueba en 2 clics** (o edita o descarta con un motivo).
5. El aviso llega a la **bandeja del simulador de la app de INACAP**, y se muestra como notificación en el celular.
6. Estudiantes y docentes pueden **reportar con foto** lo que ven cerca de la sede.

## Roles de prueba

| Rol | Correo | Código |
| --- | --- | --- |
| Administrador de Sede (decide) | admin.sede@prueba.cl | 1111 |
| Estudiante | estudiante@prueba.cl | 2222 |
| Docente | docente@prueba.cl | 4444 |
| Administrador TI (umbrales) | admin.ti@prueba.cl | 3333 |

Los estudiantes reales se pueden registrar con su correo `@inacapmail.cl`. En el entorno de prueba se les entrega un código de acceso; en producción se usaría el inicio de sesión institucional.

## Estructura

```
src/index.ts       Worker: API REST + tarea horaria
src/riesgo.ts      Motor de riesgo (umbrales → nivel → recomendación)
src/canal.ts       Canal de notificación (patrón Adaptador): simulador ↔ app INACAP
schema.sql         Tablas de la base de datos D1 y datos de prueba
public/            PWA (HTML, CSS, JS, service worker, manifiesto, íconos)
test/              Emulador local para probar sin Cloudflare
wrangler.toml      Configuración de Cloudflare
```

## Probar en tu computador (sin Cloudflare)

Requiere Node 22 o superior.

```bash
npm run probar
```

Abre http://localhost:8787. La base de datos es temporal y se reinicia cada vez que lo ejecutas.

## Publicar en Cloudflare (dirección fácil)

En la Terminal, dentro de esta carpeta:

```bash
npm install                                  # instala Wrangler
npx wrangler login                           # abre el navegador para entrar a tu cuenta Cloudflare
npx wrangler d1 create alerta-sede-db        # crea la base de datos; copia el database_id que muestra
```

Pega el `database_id` en `wrangler.toml`, en lugar de `REEMPLAZAR_CON_TU_DATABASE_ID`. Luego:

```bash
npm run db:remoto                            # crea las tablas y los usuarios de prueba
npm run deploy                               # publica el Worker y la PWA
```

Al final, Wrangler muestra la dirección: `https://alerta-sede.<tu-subdominio>.workers.dev`.
El subdominio se elige en el panel de Cloudflare (Workers & Pages → tu subdominio). Si tienes un dominio propio, se puede asociar uno más corto en Settings → Domains & Routes.

## Pasar a la app oficial de INACAP (futuro)

Cuando INACAP entregue acceso a su servicio de notificaciones:

1. En `wrangler.toml` cambia `CANAL_NOTIFICACION = "inacap"`.
2. Guarda la URL y la credencial como secretos: `npx wrangler secret put INACAP_URL` y `npx wrangler secret put INACAP_TOKEN`.
3. Publica de nuevo con `npm run deploy`. El resto del sistema no cambia.

## Limitaciones conocidas del prototipo

- Las notificaciones aparecen mientras la app está abierta o en segundo plano reciente (la PWA consulta cada 20 segundos). Las notificaciones con la app totalmente cerrada (Web Push) quedan para la siguiente iteración.
- El ingreso con código es solo para el entorno de prueba; en producción se reemplaza por el login institucional.
- Las fotos se guardan comprimidas en D1 y se borran a los 30 días. Para un uso masivo se moverían a Cloudflare R2.
