# PILAR 5 — VERIFICACIÓN DE LA FOTO CON IA (antes de que cuente como prueba)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Estado: **DISEÑO APROBADO por el alumno (12-dic-2026)**. La tabla y el motor ya exigen
> la verificación en el VPS; el Worker que ejecuta la IA se implementa en la etapa
> de la app/API. Nada de esto se declara operativo antes de estarlo.
> Todo se versiona en este repositorio (criterios 3.1.3.6 / 3.1.4.8).

## Resumen para defender (memoriza esto)

> **Ninguna foto cuenta como evidencia hasta que la IA la aprueba.** La IA
> comprueba tres cosas: que la foto es real y coherente con lo que el alumno
> declara, que fue tomada en este momento y en este lugar, y después difumina
> rostros y patentes. Solo entonces la foto se publica y suma al semáforo.

## 1. Qué verifica exactamente (antes de publicar)

| # | Verificación | Cómo | Si falla |
|---|---|---|---|
| 1 | **Tomada ahora** | Hora de captura del dispositivo vs. hora del servidor (tolerancia ±10 min, zona America/Santiago) | Rechazo: `ia_motivo='foto_no_actual'` |
| 2 | **En ese lugar** | GPS de la foto dentro de la geocerca de Maipú; se calcula y guarda `distancia_sede_m` | Rechazo: fuera de zona |
| 3 | **Captura real, no galería** | La foto se toma desde la cámara dentro de la app (CameraX); no se acepta imagen subida desde galería | Rechazo: `origen_no_camara` |
| 4 | **No reutilizada** | Hash SHA-256 de la imagen + hash perceptual anti-reciclaje contra reportes previos | Rechazo: `foto_reutilizada` |
| 5 | **Coincide con lo declarado** | Modelo de visión de Workers AI responde JSON estructurado: ¿se ve lo de la categoría/descripción? (p. ej. barricada, accidente, anegamiento) con confianza | Confianza < 0,70 → revisión humana de Operaciones; no cuenta hasta aprobar |
| 6 | **Anonimización** | Detección de rostros y placas patentes; se difuminan las cajas detectadas **antes** de guardar/publicar (Ley 21.719) | Sin anonimizar: no se publica ni cuenta (`imagen_anonimizada=false` queda fuera del conteo, ya implementado en el motor) |

Resultado guardado por reporte: `ia_estado` (`APROBADA` / `RECHAZADA` / `EN_REVISION`), `ia_confianza`, `ia_motivo`, `foto_hash_sha256`, `foto_capturada_at` y el detalle completo en `verificacion_json` (JSONB auditable en PostgreSQL).

**Límite honesto:** la IA reduce el fraude, no lo elimina al 100 %. Por eso el diseño suma defensa en capas: cámara in-app + hora/GPS + hash + visión IA + votación de la comunidad (CU-06). Una atestación de dispositivo (Play Integrity) queda como mejora futura, declarada como tal.

## 2. Cómo se conecta con Cloudflare Workers AI (arquitectura)

```
Android (CameraX + GPS + hora)
   │  foto tomada en la app, nunca desde galería
   ▼
Worker Cloudflare (HTTPS, autenticado MS-01)
   ├─ 1) Chequeos duros: hora (±10 min), geocerca, distancia, hash anti-reuso
   ├─ 2) Workers AI · modelo de visión → ¿coincide categoría/descripción? (JSON + confianza)
   ├─ 3) Workers AI · detección → cajas de rostros y patentes → difuminar
   ├─ 4) Guardar imagen YA anonimizada en Cloudflare R2 (la cruda nunca se publica)
   └─ 5) Insertar la fila en reportes_colaborativos del VPS vía API autenticada
   ▼
PostgreSQL del VPS (red interna, sin puerto público)
   └─ Motor Pilar 5: solo cuenta ia_estado='APROBADA' + anonimizada + EXIF depurado + GPS
```

- **Modelos Workers AI de referencia** (consultar catálogo vigente al implementar): visión general tipo `@cf/meta/llama-3.2-11b-vision-instruct` para la pregunta de coherencia con respuesta JSON; detección de objetos tipo `@cf/facebook/detr-resnet-50` para ubicar rostros/patentes a difuminar.
- **Sin exposición de la BD:** PostgreSQL sigue sin puerto público (decisión de seguridad §7 de la bitácora). El Worker no escribe directo en la BD: la fila llega por la API del servidor con token propio, o al revés, la app golpea primero el Worker y este orquesta la inserción autenticada.
- **Registro auditable:** cada veredicto de la IA queda en `verificacion_json`; un rechazo no borra la evidencia del intento, queda para moderación.

## 3. Qué ya está implementado hoy (VPS, 12-dic-2026)

- Tabla `reportes_colaborativos` con `distancia_sede_m`, `exif_depurado`, `imagen_anonimizada` y las columnas de verificación IA (`ia_estado`, `ia_confianza`, `ia_motivo`, `foto_hash_sha256`, `foto_capturada_at`, `verificacion_json`) — aplicadas con `ALTER TABLE IF NOT EXISTS` en el esquema del capturador.
- El motor (Pilares 2, 3 y 5) **solo cuenta** reportes con `ia_estado='APROBADA'`, imagen anonimizada, EXIF depurado y GPS. Verificado con prueba SQL transaccional (rollback): el reporte sin anonimizar quedó fuera del conteo.
- **Pendiente honesto:** el Worker de Cloudflare con la IA y la app Android que captura desde cámara. Hasta entonces la tabla está vacía y el Pilar 5 cuenta 0 (limitación declarada en el informe).

## 4. Defensa en una frase por capa

Cámara in-app (no galería) → hora y GPS (ahora, aquí) → hash (no reciclada) → visión IA (es lo que dices) → difuminado (rostros/patentes fuera) → comunidad vota (5 netos = verificado). Ningún control solo basta; juntos, la foto que llega al semáforo es evidencia, no un rumor con imagen.
