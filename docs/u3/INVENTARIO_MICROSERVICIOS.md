# INVENTARIO DE MICROSERVICIOS — ALERTA SEDE (TIHV43 · Unidad 3)

> Foto real al **14-dic-2026**: sistema completo en VPS `trackvps`, app Android,
> Worker IA, panel público y QA end-to-end ejecutado. Todo versionado en GitHub
> (`alexispferrada-wq/alerta-sede`). Producto de usuario: **app Android (Kotlin)**.
> El scaffold React/Node (`app/`, `src/`) es laboratorio/referencia U2, no entregable.

## Tabla resumen

| MS | Función (diseño U2) | En VPS hoy | App usuario | Estado real |
|---|---|---|---|---|
| **MS-01 Auth/RBAC** | Login, roles, JWT, biometría B2 | ✅ API demo por rol (`@correoinacap.cl`, PBKDF2 + token HMAC, RBAC servidor). Sin SSO RUT INACAP | ✅ Login por rol + huella/PIN nativo en Botón 2 | 🟡 **Parcial**: demo declarado; falta SSO institucional |
| **MS-02 Ingesta** | 5 pilares + semáforo | ✅ `capturador` (clima 5 min + proyección 3 h + motores P1–P5), `noticias` (RSS 15 min + latido), `oficiales` (GDACS/SENAPRED horario) | ✅ Semáforo + detalle por pilar + botón buscar <3 km (Admin) | 🟢 **Cumple** (Metro vía noticias/reportes, sin API directa) |
| **MS-03 Doble Botón** | Botón 1 → Botón 2 (4-Eyes + auditoría) | ✅ API + tabla `solicitudes_alerta` (checklist, color, peso, medida/hora, snapshot, sello SHA-256) | ✅ Botón 1 checklist/color/evidencia; Botón 2 huella/PIN + medida/hora | 🟢 **Cumple núcleo**; hash-chain externa = etapa siguiente |
| **MS-04 Push** | Difusión masiva <2 s (FCM + Teams) | ❌ Sin FCM real; Teams **descartado** en U3 | 🟡 Aviso inmediato en app + notificación local por rol (polling 30 s) | 🟡 **Parcial honesto**: aviso in-app sí; FCM a 4.302 = etapa siguiente |
| **MS-05 Reportes** | Foto+GPS, feed, votación | ✅ Worker IA (hash, anti-pantalla, visión, DETR) → API difumina (Pillow) → VPS; voto API 1×persona | ✅ Alumno sube foto/GPS; staff ve feed/foto; **sin voto UI de alumno** | 🟡 **Parcial**: voto solo API; feed solo staff/panel |

## Panel público y despliegue

| Pieza | Estado |
|---|---|
| **API** `alertasede.tusitioya.cl` | ✅ Delgado (`api_semaforo.py`): semáforo, auth, reportes (foto verificada obligatoria, ≤9 km), votos, alertas, SENAPRED manual, búsqueda <3 km, historial |
| **Panel** `parametros.tusitioya.cl` | ✅ HTML servido por la API: KPIs 24 h/7 d/30 d, gráficos de lluvia, detalle por pilar con regla, conteos, reportes y alertas con parámetros al autorizar + sello |
| **Worker IA** | ✅ `alerta-sede-ia.workers.dev/verificar-foto`: hash KV anti-reuso, heurística anti-pantalla, visión (umbral 0,8), DETR |
| **Base de datos** | ✅ PostgreSQL 16 operativo simplificado (12 tablas) + JSONB; esquema U2 completo versionado, no aplicado íntegro |
| **Túnel/DNS** | ✅ Cloudflare Tunnel: `alertasede` y `parametros` → `127.0.0.1:8091` |
| **Tests** | ✅ QA E2E real 13-14 dic (`docs/u3/evidencias/QA_E2E_2026-12-13.md`) + suite U2 de referencia 18/18. Suite formal U3 en CI = etapa siguiente |

## Deudas declaradas (etapa siguiente, en Word §7.1.1)

1. FCM masivo real + segmentación por jornada/horario del Vicerrector.
2. SSO INACAP (RUT) y rol Docente; biometría institucional.
3. Feed + voto del alumno en la app (hoy voto solo API).
4. Auditoría con cadena de hash externa (RFC 3161); hoy sello SHA-256 por resolución en BD.
5. iOS, Redis/WebSocket/SMS del diseño U2.
