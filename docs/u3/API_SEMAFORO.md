# API DEL SEMÁFORO — ALERTA SEDE (MS-02, solo lectura)

> Proyecto Alerta Sede · TIHV43 · INACAP Sede Maipú
> Servicio `alerta-api` en el VPS (Docker, red interna `alerta-net`). Publicado
> **solo en `127.0.0.1:8091`** del servidor: ningún puerto público nuevo. La
> exposición al exterior llegará con el dominio `alertasede.tusitioya.cl`
> mediante proxy inverso y autenticación (etapa de integración).

## Endpoints

| Ruta | Método | Descripción |
|---|---|---|
| `/health` | GET | `{"ok": true, "servicio": "api-semaforo"}` |
| `/api/semaforo` | GET | Nivel global + última evaluación guardada de cada pilar (P1–P5), con su motivo |
| cualquier otra | GET | 404 JSON |
| escritura | POST | 405 (API de solo lectura) |

## Respuesta de `/api/semaforo` (ejemplo de forma)

```json
{
  "sistema": "Alerta Sede",
  "generado_at": "2026-12-12T17:00:00+00:00",
  "nivel_global": "VERDE",
  "resumen_niveles": {"VERDE": 5, "AMARILLA": 0, "ROJA": 0, "SIN_DATOS": 0},
  "pilares": {
    "pilar1_lluvia": {"evaluated_at": "...", "intensidad_mm_h": 0.12, "acum24_mm": 13.5, "nivel": "VERDE", "motivo": "..."},
    "pilar2_protestas": {"noticias_recientes": 0, "reportes_agrupados": 0, "nivel": "VERDE", "motivo": "..."},
    "pilar3_accidentes": {"noticias_recientes": 0, "medios_distintos": 0, "nivel": "VERDE", "motivo": "..."},
    "pilar4_alertas_oficiales": {"senapred_nivel": null, "gdacs_relevantes": 0, "nivel": "VERDE", "motivo": "..."},
    "pilar5_reportes": {"verificados_vigentes": 0, "agrupados_max": 0, "nivel": "VERDE", "motivo": "..."}
  }
}
```

- `nivel_global`: el peor nivel entre los pilares presentes (ROJA > AMARILLA > SIN_DATOS > VERDE). El detalle por pilar siempre viaja completo: el global nunca reemplaza el motivo de cada pilar.
- Sin escrituras: la API solo lee las tablas `evaluaciones_pilar1..5` que el motor ya mantiene.

## Probarla (desde el VPS)

```bash
curl -s http://127.0.0.1:8091/health
curl -s http://127.0.0.1:8091/api/semaforo | python3 -m json.tool
docker compose logs --tail=20 api
```

## Siguiente paso

La app Android consume esta misma respuesta (niveles + motivos) sin lógica duplicada: el servidor sigue siendo la única fuente de verdad del semáforo. La publicación pública (dominio + proxy inverso + token) se decide en la etapa de integración, sin abrir la base de datos.
