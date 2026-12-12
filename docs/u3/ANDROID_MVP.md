# APP ANDROID (MVP) — PLAN Y ALCANCE HONESTO

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Plataforma de destino definida en el informe: **Android Studio (Kotlin)**.
> Estado del entorno (verificado 12-dic-2026 en este Mac): Android Studio
> instalado, SDK completo, emulador con imagen `arm64-v8a` (Apple Silicon),
> Java propio de Android Studio (JBR). No falta descargar nada crítico.

## ¿Es muy complicado? Veredicto honesto

**Depende del alcance. La parte visual del semáforo es fácil; el sistema completo no.**

| Alcance | Complejidad | Qué incluye |
|---|---|---|
| **MVP recomendado** | 🟢 Baja (horas) | Una pantalla: nivel global + las 5 tarjetas de pilares (nivel, motivo, hora) consumiendo `GET /api/semaforo` en vivo + botón Actualizar. Sin login, sin escritura |
| Intermedio | 🟡 Media (días) | MVP + autorefresco, detalle por pilar, modo offline con caché, publicación pública de la API (dominio + token) |
| Completo (diseño U2) | 🔴 Alta (semanas) | Login RBAC + reportar con foto/GPS + verificación IA (Worker) + Doble Botón con biometría + push FCM. Es el producto final de la arquitectura, no el MVP de la defensa |

Recomendación: **MVP primero** (es lo que se puede demostrar en vivo en la defensa: el teléfono mostrando el semáforo real del VPS, incluido el Pilar 1 en AMARILLA por datos reales). Los simuladores HTML quedan como laboratorio de reglas; la app no duplica lógica: solo pinta lo que el servidor ya calculó.

## Cómo se conecta el emulador con la API (sin abrir nada público)

La API hoy escucha solo en `127.0.0.1:8091` del VPS. En el Mac de desarrollo:

```bash
ssh -L 8091:127.0.0.1:8091 trackvps   # túnel, dejar corriendo
```

El emulador Android llega al Mac anfitrión en `http://10.0.2.2:8091/api/semaforo`. Para teléfono físico, la vía es la publicación con dominio `alertasede.tusitioya.cl` + proxy inverso + token (etapa siguiente, ya documentada en `API_SEMAFORO.md`).

## Estructura mínima del proyecto (Kotlin + Jetpack Compose)

- `MainActivity.kt`: una sola pantalla con estado (`StateFlow` o `mutableStateOf`).
- `SemaforoClient.kt`: `HttpURLConnection` (sin dependencias externas) o OkHttp; parseo con `org.json` (incluido en Android).
- `PilaCard.kt`: tarjeta por pilar — color por nivel + etiqueta textual + motivo + hora de evaluación.
- Permiso `INTERNET` en el manifiesto; `usesCleartextTraffic` solo en debug (la API local no tiene TLS todavía).
- Sin lógica de reglas en el teléfono: cero umbrales duplicados.

## Checklist de implementación

- [ ] Crear proyecto en Android Studio (Empty Activity, Compose) dentro del repo (`android/`)
- [ ] Cliente HTTP a `10.0.2.2:8091/api/semaforo` + modelo de respuesta
- [ ] Pantalla: nivel global + 5 tarjetas con nivel/motivo/hora + botón Actualizar
- [ ] Túnel SSH activo y prueba en emulador con datos reales
- [ ] Capturas de evidencia + APK de prueba versionado
- [ ] (Etapa siguiente) Publicación pública de la API y teléfono físico
