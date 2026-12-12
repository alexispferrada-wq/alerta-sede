# INVENTARIO DE MICROSERVICIOS — ALERTA SEDE (TIHV43 · Unidad 3)

> Foto real al **12-dic-2026**: código de referencia U2, despliegue en VPS
> `trackvps`, app de usuario y pruebas. Todo versionado en este repositorio.
> Kanban: issue #27 (Project #3). Producto de usuario definido con el docente:
> **app Android (Kotlin, Android Studio)**. El scaffold React (`app/`) es
> laboratorio/historia, no el entregable.

## Tabla resumen

| MS | Función (diseño U2) | Código referencia en repo | En VPS hoy | App usuario | Pruebas U2 | Estado |
|---|---|---|---|---|---|---|
| **MS-01 Auth/RBAC** | Login institucional, roles y permisos, JWT, FaceID Botón 2 | `src/security/secureCoding.mjs` (roles, `authorizeRBAC`, tokens, AES-256-GCM) | ❌ Nada desplegado | ❌ Android pendiente | PU-02/05/06, PS-01/02 ✅ | 🟡 Referencia probada, no conectada |
| **MS-02 Ingesta** | Capturar 5 pilares, evaluar umbrales, generar prealerta | `ingestExternalRiskSignal` (clima/Metro/SENAPRED) | ✅ **Capturador clima + motor Pilar 1** (`capturas`, `evaluaciones_pilar1`) | ❌ Pendiente (recibe datos vía API futura) | PU-01, PI-01 ✅ + motor Python probado (8 casos) | 🟢 **Parcial avanzado** (solo Pilar 1) |
| **MS-03 Doble Botón** | Botón 1 Operaciones → Botón 2 Vicerrector (4-Eyes + auditoría) | `executeButton1/2`, `enforceFourEyesRule`, cadena SHA-256 | ❌ Sin API ni tablas de alertas | ❌ Consolas Android pendientes | PI-02, PS-02 ✅ | 🟡 Referencia probada, no desplegada |
| **MS-04 Push** | Difusión masiva < 2 s (FCM + Teams) | Simulación por lotes en `executeButton2…` (tokens falsos) | ❌ Sin FCM real | ❌ Android/FCM pendiente | PR-01 (simulado) ✅ | 🟡 **Solo simulado** — declarar limitación |
| **MS-05 Reportes** | Reporte con foto+GPS, feed, votación comunitaria | `createCollaborativeReport`, geocerca, strip EXIF, votos | ❌ Sin endpoint de subida ni storage | ❌ Android pendiente | PU-03/04, PI-03, PS-05 ✅ | 🟡 Referencia probada, no conectada |

## Detalle por pieza transversal

| Pieza | Hoy | Estado |
|---|---|---|
| **Base de datos** | `sql/schema_alerta_sede_postgresql.sql` (9 tablas U2) **no aplicado** en el VPS. En `alerta-pg` solo existen `capturas` + `evaluaciones_pilar1` | 🟡 Esquema listo, despliegue parcial |
| **Tests** | `tests/run_all_tests.mjs` — **18/18** sobre módulos JS de referencia. El motor Python del VPS se probó ad-hoc (8 casos Pilar 1), aún sin suite formal | 🟡 Falta suite U3 formal |
| **App usuario** | Scaffold React (`app/`, pantallas placeholder) — dirección cambió a **Android Kotlin** por instrucción del docente | 🔴 Rehacer en Android |
| **Informe Word** | Secciones I–II + regla Pilar 1 y Pilar 2 en §5.1.1 | 🟡 En llenado por secciones |
| **Documentación** | `docs/u3/` (rúbrica, despliegue VPS, Pilar 1, Pilar 2, este inventario) | 🟢 Al día y en GitHub |

## Deudas técnicas detectadas (a resolver en implementación U3)

1. **Claves demo por defecto** en `secureCoding.mjs` (fallback si no hay variables de entorno): deben pasar a configuración obligatoria por entorno, sin valores en código.
2. **Semáforo U2 original incompleto:** el código JS solo mira lluvia/Metro/SENAPRED. La regla completa por pilar (Pilar 1 implementada; Pilar 2 decidida; Pilares 3–5 por definir) debe unificarse en el motor del servidor.
3. **MS-04 sin FCM real:** requiere proyecto Firebase o declaración honesta de simulación (criterio 3.1.6.12).
4. **Sin API pública:** hoy el VPS solo captura; Android necesitará endpoints (auth, semáforo, incidentes, reportes, botones) — aún no construidos.

## Orden de implementación recomendado (a decidir)

1. **MS-02 completo:** capturador de noticias (Pilar 2/4) + reglas Pilares 2–5 en el motor.
2. **API + MS-01:** servicio Node en el VPS con login demo institucional y RBAC (sobre la lógica U2, sin claves demo).
3. **MS-03/MS-05:** endpoints de doble botón y reportes (con subida de fotos y agrupación por incidente).
4. **App Android:** consume API; MS-04 push real o simulado declarado.
5. **Pruebas U3 formales** sobre lo desplegado (no solo sobre la referencia JS).

## Criterios U3 cubiertos por este inventario

- 3.1.3.6 Colaboración: Kanban Project #3 actualizado el mismo día de cada trabajo (issues #25, #26, #27…).
- 3.1.4.8 Documentación: este archivo + `DOCUMENTACION_DESPLIEGUE_VPS.md` en el repo.
- 3.1.6.12 Comparación: brechas referencia vs. despliegue real declaradas arriba, sin maquillaje.
