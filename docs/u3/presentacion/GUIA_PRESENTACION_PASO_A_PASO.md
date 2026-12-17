# GUÍA PASO A PASO — Exposición oral Alerta Sede (14 láminas, 15 min)

> Léelo así: en cada lámina solo hay **HAGO** (qué tocas) y **DIGO** (tu frase exacta).
> Tus mismas frases ya están en las **notas del orador** del PPTX (Vista del presentador).

## ANTES DE ENTRAR (checklist, 2 minutos)
1. PPTX abierto en modo presentación: `Presentacion_ProyectoIntegrado_AlertaSede.pptx`
2. Teléfono desbloqueado, app AlertaSede cerrada, batería cargada.
3. Dos pestañas listas en el navegador: panel `parametros.tusitioya.cl` y la demo HTML.
4. Agua a mano. Respira. No te disculpes por nada: lo que falta está declarado.

## REPARTO DE LOS 15 MINUTOS
L1 0:30 · L2 1:00 · L3 1:00 · L4 1:00 · L5 1:30 · L6 1:00 · L7 1:00 · L8 1:00 · **L9 demo 3:00** · L10 0:30 · L11 0:45 · L12 1:00 (incluye verificación Docker) · L13 0:45 · L14 0:15 = **15:00**.
Si la demo falla: recorta L10–L11 a 30 seg cada una (capturas) y sigue con Plan B/C sin detenerte.

## LÁMINA POR LÁMINA

### L1 · Portada (30 seg)
- **HAGO:** Nada. Solo saluda.
- **DIGO:** «Presento Alerta Sede, un núcleo funcional ya desplegado, no solo un diseño. En 10 minutos: problema, solución, demostración en vivo y brechas honestas.»
- Trampa típica: nombre y grupo. «Alexis Ferrada Pérez, Grupo G08, Proyecto Integrado TIHV43.»

### L2 · El problema (1 min)
- **HAGO:** Señala los 3 bullets, nada más.
- **DIGO:** «El problema no es la lluvia: es que el aviso llega cuando la emergencia ya afecta las calles y la gente ya salió de su casa.»
- Dato clave: el 92% salió de la **encuesta U1** (test Q52).

### L3 · La solución, 5 pilares (1 min)
- **HAGO:** Recorre P1 a P5 con el dedo de arriba hacia abajo.
- **DIGO:** «Cinco pilares, un semáforo. Ningún pilar suspende solo: genera prealerta para decisión humana.»

### L4 · Regla del semáforo (1 min)
- **HAGO:** Nada.
- **DIGO:** «Un solo pilar en Roja tiñe todo el sistema. Y si una fuente cae, el sistema lo dice en vez de inventar un Verde.»

### L5 · Cada pilar (1 min) — lámina tabla
- **HAGO:** No leas la tabla completa. Solo di la regla simple.
- **DIGO:** «Cada pilar mira una cosa distinta. Si ve una señal, se pone amarillo. Si esa señal se confirma, se pone rojo. Si la fuente no responde, dice sin datos y no inventa un verde.»

### L6 · Sin puntos (1 min)
- **HAGO:** Nada.
- **DIGO:** «Antes se sumaban puntos. Ahora no: el semáforo grande copia al peor pilar chiquito. Uno solo en rojo basta. Dos amarillos no se suman.»
- Si pregunta por el cambio U2→U3: test Q54.

### L7 · Arquitectura (1 min)
- **HAGO:** Nada.
- **DIGO:** «React de la U2 quedó como laboratorio. El entregable U3 es esta app y estos servidores, ya corriendo.»
- Si pregunta «¿y el Metro?»: test Q55. «¿BD relacional o no?» test Q64.

### L8 · Doble Botón (1 min)
- **HAGO:** Nada.
- **DIGO:** «Nadie suspende solo. El checklist evita el sello de goma: obliga a mirar la evidencia antes de elevar.»
- Si pregunta qué ve el Vicerrector: la tarjeta le muestra color y peso del Admin, la **foto anonimizada de origen** y le exige **su propio checklist de 3 casillas** (pilar, foto, oficiales) antes de autorizar.

### L9 · DEMOSTRACIÓN EN VIVO (2 min) ⭐

> **PPT NUEVO (DIBUJOS):** L3 tiene los 5 pilares en 1 sola lámina visual (5 tarjetas con DIBUJOS grandes: nube con lluvia, gente protestando con pancarta, choque con fuego, edificio autoridad con sello y vecino con celular+pin GPS). L4: el grande copia al peor. L5: flecha 1 señal → amarilla → confirmar → roja. L7 y L8 también con dibujos de flujo. Mira las tarjetas, no leas la tabla vieja.
- **HAGO (guion clic a clic, Plan A — teléfono real):**
  1. Abre AlertaSede → login alumno (ya viene precargado demo).
  2. Toca **«Alerta Incidencia»**.
  3. Elige categoría (ej. barricada/protesta), saca foto **con la cámara** (nunca galería).
  4. Muestra GPS y los criterios visibles. Enviar bloqueado sin foto verificada.
  5. Envía. Di: «fue a la API, lo verificó la IA y se anonimiza antes de guardarse».
  6. Cierra sesión → entra como Admin → pestaña **Alertas** → deja **AMARILLA ✓** (ROJA solo con peso ALTO) → escribe título y motivo → marca las **3 revisiones** (semáforo, reportes, oficiales) → toca el **reporte de origen** (abajo dice su peso ALTO/MEDIO/BAJO) → recién ahí se habilita **«Elevar alerta (Botón 1)»**.
  7. Cierra sesión → entra como Vicerrector → pestaña **Solicitudes (1)** → en la tarjeta revisa lo que mandó el Admin: **color + peso**, la **foto de origen** (anonimizada) y su checklist ✓ → marcas **tu revisión** (pilar, foto y oficiales) → escribes medida + hora → **Botón 2** con huella/PIN.
  8. **Emulación de la notificación:** aparece la tarjeta «🔔 AlertaSede · ahora» marcada EMULACIÓN LOCAL y la notificación queda en la bandeja del teléfono (baja la barra para mostrarla). Di: «Así llegaría el push a la comunidad; el envío masivo FCM es la etapa siguiente». Si no hay solicitud pendiente, toca **«📲 Probar emulación de notificación (ejemplo)»**.
- **DIGO al partir:** «Ahora van a verlo en vivo en mi teléfono: así sube un alumno un reporte real, con foto de cámara, GPS e IA.»
- **Plan B (si el teléfono falla):** demo HTML `Demo_Android_Simulada_AlertaSede.html`, mismo guion con clics. Sin drama: «Sigo con la demo clicable, mismo flujo.»
- **Plan C (si todo falla):** panel en vivo + capturas de L10/L11.

### L10 · Capturas Android (30 seg; 20 seg si L9 salió bien)
- **HAGO:** Nada. Si L9 salió bien, solo: «Esto mismo que vieron, en captura.»
- **DIGO:** «Esta es la app real instalada en mi teléfono. El alumno parte desde el inicio estilo APP INACAP y su único acceso funcional es reportar.»

### L11 · Tres roles (30 seg)
- **HAGO:** Nada.
- **DIGO:** «El mismo teléfono recorre los tres roles: el alumno reporta, el administrador eleva con checklist y el vicerrector autoriza con medida y hora. Si el segundo botón rechaza, no hay difusión.»

### L12 · Evidencia viva (30 seg)
- **HAGO:** Señala la franja `docker ps` abajo a la izquierda: «Verificado hoy en el VPS: los 5 servicios alerta-* están Up hace 3–4 días y alerta-pg healthy». Después muestra el panel en el navegador si puedes (1 clic). Datos de hoy, no capturas.
- **DIGO:** «Pueden abrir el panel ahora mismo desde su celular: son datos reales del servidor, no capturas.»

### L13 · Brechas honestas (45 seg) — NO te saltes esta lámina
- **HAGO:** Nada.
- **DIGO:** «Declaro las brechas en el informe en vez de prometer el menos de 2 segundos de la U1 como hecho. Hoy emulo la llegada en el teléfono con notificación local; el envío masivo FCM institucional es la etapa siguiente.»
- Frase puente si te atacan: «Eso está declarado en la Sección 7.1.1 como etapa siguiente.»

### L14 · Cierre (15 seg + preguntas)
- **HAGO:** Manos tranquilas, miras al profesor.
- **DIGO:** «Alerta Sede opera hoy con datos reales del perímetro de Maipú. La difusión masiva institucional es el paso siguiente, ya recomendado en el informe. Gracias, quedo atento a sus preguntas.»

## SI TE QUEDAS EN BLANCO (frases salvavidas)
- «Eso está en la Sección 7.1.1 del informe: lo declarado como brecha es…»
- «En simple: [repite la frase DIGO de la lámina].»
- «Lo muestro en el panel ahora: [abre parametros.tusitioya.cl].»
- Nunca inventes: si no sabes, dilo: «No lo implementé en esta etapa; es la recomendación siguiente.» Eso suma, no resta.

## LAS 20 PREGUNTAS TÍPICAS DEL PROFESOR (ya están en tu test, Q51–Q70)
1. U1→U2→U3: diagnosticar, diseñar, construir (Q51)
2. ¿De dónde sale el 92%? Encuesta U1 (Q52)
3. ¿Y el aviso <2 s a 4.302? Meta de diseño; FCM es etapa siguiente (Q53)
4. ¿Por qué sin puntaje ahora? Manda el peor pilar (Q54)
5. ¿Y el Metro? Corroboración RSS + reportes + Operaciones (Q55)
6. ¿1,5 km → 9 km? Ajuste declarado, regla probada ≤9 km (Q56)
7. ¿JWT/FaceID de la U2? Real U3: PBKDF2/HMAC + huella/PIN (Q57)
8. ¿Una sola persona autoriza sola? No: roles distintos + huella/PIN (Q58)
9. ¿Si rechaza el Botón 2? RECHAZADA con sello, no hay difusión (Q59)
10. ¿Se cae una fuente en vivo? SIN DATOS / EN ESPERA, nunca Verde (Q60)
11. ¿La IA rechaza fotos falsas? Probado en QA: pantalla y sin evidencia rechazadas (Q61)
12. ¿Por qué el alumno no ve semáforo ni vota? Anti-pánico + canal directo (Q62)
13. ¿Por qué Android y no React? Android es el entregable U3 (Q63)
14. ¿BD relacional o no? PostgreSQL + JSONB (Q64)
15. ¿Cómo reproduzco el despliegue? Docker Compose desde el repo (Q65)
16. ¿Suite en CI? No declarada; QA E2E sí, CI es recomendación (Q66)
17. ¿Qué midió el 300/300? Solo lectura, p95 ≈ 0,73 s (Q67)
18. ¿Equipo de uno solo + IA? Kanban 27/27, roles por fase, IA declarada (Q68)
19. ¿108 HH fue costo real? Estimación de planificación U1 (Q69)
20. ¿Qué sigue después? SSO + FCM primero (Q70)
