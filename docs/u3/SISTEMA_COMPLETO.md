# SISTEMA COMPLETO — PLAN PARA NOTA MÁXIMA (7,0)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Decisión del alumno (12-dic-2026): construir el **sistema completo** estipulado
> en U1/U2, con ingeniería aumentada, en lugar de solo el MVP.
> Meta: que cada afirmación del informe tenga un componente funcionando y
> demostrable en la defensa (17-dic). Todo se versiona y se registra en Kanban.

## Lo que ya está (base real, no se rehace)

- VPS con 5 motores del semáforo evaluando datos reales cada 5 min + capturadores (clima, noticias, oficiales GDACS/SENAPRED).
- PostgreSQL con capturas, noticias, alertas oficiales, reportes (columnas IA) e historial de evaluaciones.
- API de solo lectura `/api/semaforo` (localhost del VPS).
- Informe U3 completo; simuladores de laboratorio de los 5 pilares.

## Lo que falta para el sistema completo (orden de construcción)

### P0 — Imprescindible para la defensa (primero)

1. **API completa** (extender `alerta-api`): login RBAC con usuarios de demostración institucionales (token propio), `POST /api/reportes` (recibe foto+GPS+categoría → pasa por Worker IA → fila `APROBADA`/`RECHAZADA`), votación (`POST /api/reportes/{id}/votar`), Doble Botón (`POST /api/alertas` Botón 1 → `POST /api/alertas/{id}/autorizar` Botón 2 con auditoría), ingreso manual SENAPRED de Operaciones.
2. **App Android completa por rol**: login demo por rol (Estudiante/Admin/Vicerrector), semáforo en vivo, feed de reportes, **capturar foto con cámara + GPS + distancia**, veredicto IA visible, votar, y flujo Doble Botón (Admin eleva → Vicerrector autoriza; en emulador la biometría se simula con PIN de dispositivo, declarado).
3. **Worker Cloudflare IA**: `POST /verificar-foto` con Workers AI (visión: coherencia categoría; detección: rostros/patentes → difuminar) + R2 para la imagen anonimizada + hash anti-reuso. **Verificado 12-dic-2026:** Wrangler está instalado y la sesión OAuth del alumno ya está activa en su cuenta de Cloudflare **con permiso `ai` (write)** — la conexión con Workers AI ya existe, no hay que registrar nada. Único ajuste pendiente: la sesión actual no trae el permiso de R2, por lo que al crear el bucket se re-ejecuta `wrangler login` (una interacción del alumno en el navegador) o se usa KV como respaldo temporal.
4. **Conexión real en demo**: túnel SSH para emulador (ahora) → dominio `alertasede.tusitioya.cl` + proxy inverso + token (cierre).

### P1 — Suma nota (después de P0)

5. Push: FCM real si hay proyecto Firebase del alumno; si no, notificación local en la app + registro de despacho simulado auditable (declarado).
6. Suite de pruebas automatizadas del sistema completo (API + reglas + flujo de reporte) ejecutable en un comando.
7. Actualizar el informe: pasar 5.3/7.1 de «etapa siguiente» a «implementado» con la evidencia nueva, sin reescribir lo ya verificado.

### P2 — Declarado como evolución (no bloquea la defensa)

8. Play Integrity / anti-spoofing de cámara, publicación en Play, esquema U2 completo aplicado íntegro, particionamiento de tablas.

## Costos e infraestructura (sin sorpresas)

- **Cloudflare Workers AI + R2:** los niveles gratuitos cubren una demo académica (miles de inferencias y almacenamiento acotado); no se requiere plan pagado para la defensa.
- **Firebase/FCM:** plan gratuito (Spark) suficiente para push de prueba.
- **VPS y dominio:** ya disponibles; el dominio solo necesita el registro DNS.
- **Créditos de IA de codificación (plan del alumno):** el agente no tiene acceso a la facturación del proveedor del alumno; el uso se revisa en el panel del propio servicio. La calidad del sistema no depende de pagar más: depende de este orden P0→P1→P2.

## Orden de ejecución inmediata

Fase 1: API completa en el VPS → Fase 2: Worker IA desplegado → Fase 3: app Android completa en emulador → Fase 4: conexión pública (dominio) → Fase 5: pruebas + actualización del informe + ensayo de defensa.

Lo único que requiere al alumno en persona: refrescar el `wrangler login` solo si el bucket R2 lo exige (la sesión ya está activa con permiso de IA), crear el proyecto Firebase si se quiere FCM real, y aprobar la creación del registro DNS. Todo lo demás lo construye el agente con ingeniería aumentada y verificación en cada fase.
