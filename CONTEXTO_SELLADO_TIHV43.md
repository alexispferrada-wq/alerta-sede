# CONTEXTO SELLADO — PROYECTO INTEGRADO TIHV43 · ALERTA SEDE

> **Fuente única de verdad** para retomar el proyecto. Generado tras la reconciliación
> de copias y el sellado del entorno (10-dic-2026). Si algo contradice este archivo,
> este archivo manda (y hay que corregir el que se desvió).

---

## 1. Ficha del Ramo

| Campo | Valor |
| :--- | :--- |
| **Asignatura** | Proyecto Integrado (`TIHV43`) |
| **Sección** | `V-FB50-N4-P14-C1/V Maipú FB5` — Grupo `G08` |
| **Institución** | INACAP Sede Maipú |
| **Área** | Tecnologías de Información y Ciberseguridad |
| **Estudiante** | Alexis Patricio Ferrada Pérez |
| **Docente evaluador** | Manuel Esteban Rojas Villarroel |
| **Proyecto** | **Alerta Sede** — Ecosistema multi-riesgo y alerta temprana con Doble Botón (4-Eyes) |
| **Repositorio** | `https://github.com/alexispferrada-wq/alerta-sede` (PRIVADO) |

---

## 2. Estado del Proyecto

| Etapa | Estado | Entregable principal |
| :--- | :--- | :--- |
| **Unidad 1** — Diagnóstico del Problema Informático | ✅ Entregada / aprobada | `INFORME_DIAGNOSTICO_U1_ALERTA_SEDE.md` + `.docx` |
| **Unidad 2** — Diseño de la Solución (Arquitectura 4+1, Microservicios) | ✅ Entregada | `INFORME_DISENO_U2_ALERTA_SEDE.md` + `Sumativa_02_2026_Alexis_Ferrada.docx` |
| **Unidad 3** — (siguiente) | 🔜 **Próximo paso** | Pauta aún no localizada: pedirla antes de inventar |

> **Regla del alumno:** U1 y U2 ya se entregaron. No reescribir lo entregado;
> anotar diferencias y congelarlas con hash. La Unidad 3 es la que sigue.

---

## 3. Ubicaciones Canónicas (verificadas)

| Ruta | Rol |
| :--- | :--- |
| `~/INACAP/01-Proyecto-Integrado-Alerta-Sede/Entregas-y-Diseno-U1-U2/` | Entregas, informes y diagramas U1/U2 |
| `~/alerta-sede` | Repositorio canónico (código, SQL, tests, docs). En sync con GitHub `origin/main = a28361f` |
| `~/INACAP/01-Proyecto-Integrado-Alerta-Sede/repo-alerta-sede` | Symlink → `~/alerta-sede` (no es una copia) |
| `~/.gemini/antigravity/scratch/alerta-sede` | Snapshot histórico Antigravity. **Solo lectura**, contenido íntegro en la canónica. NO tocar |

**Conclusión de reconciliación (10-dic-2026):** las 3 copias no divergen. La copia de
Antigravity (`HEAD 7259fd6`) es un ancestro exacto de la canónica (`HEAD a28361f`);
la canónica contiene todo + 18 commits U2. GitHub ya está al día con lo commiteado.

---

## 4. Arquitectura de la Solución (resumen ejecutable)

- **Paradigma:** Modelo de Vistas 4+1 de Kruchten (ISO/IEC/IEEE 42010).
- **Estilo:** Arquitectura de **Microservicios Desacoplados** (mandato Prof. Rojas).
- **5 Microservicios:**
  1. **MS-01** Auth/RBAC (SSO INACAP, JWT, WebAuthn/FaceID).
  2. **MS-02** Ingesta Multi-Riesgo (5 pilares: lluvia, protestas, tránsito, noticias, reportes).
  3. **MS-03** Escalamiento y Doble Botón (4-Eyes: Operaciones → Vicerrector).
  4. **MS-04** Difusión Push Masiva (FCM v1, < 2.0 s, 4.302 usuarios).
  5. **MS-05** Reportes Colaborativos (GPS geocerca Maipú + EXIF strip + votación).
- **Persistencia Políglota:** PostgreSQL 16 (estructurada 3FN) + NoSQL documental/Key-Value (ingestas crudas, caché, votación).

### Mapa de código (repositorio `~/alerta-sede`)

```text
alerta-sede/
├── AGENTS.md                      # Guía operativa del proyecto
├── CONTEXTO_SELLADO_TIHV43.md     # Este archivo (fuente única de verdad)
├── README.md                      # ADN del proyecto + Kanban + alineación OE-HDU-RF-RNF
├── src/
│   ├── db/polyglotStore.mjs       # Persistencia Políglota (SQLite ejecutable + NoSQL en memoria)
│   ├── security/secureCoding.mjs  # RBAC 6 perfiles, AES-256-GCM, JWT, sanitización OWASP, 4-Eyes
│   └── microservices/alertaEngine.mjs  # Implementación de referencia MS-01..MS-05
├── sql/schema_alerta_sede_postgresql.sql  # DDL PostgreSQL 16 (3FN, índices B-Tree <200ms)
├── scripts/                       # Diagramas U2 exportados a HTML (MER, BPMN, clases, despliegue…)
├── tests/run_all_tests.mjs        # Suite ejecutable (18 pruebas: unitarias, integración, OWASP, carga)
├── docs/                          # Informes, rúbrica, plan de trabajo, prototipos, imágenes
└── ENTREGA_FINAL_SUMATIVA_01/     # Paquetes .zip/.rar institucionales U1
```

### Resultados de pruebas (verificados 10-dic-2026)

- **18/18 pruebas APROBADAS (100 %)** con Node.js.
- Push Masivo 4.302 usuarios: motor P95 < 20 ms (proyección E2E FCM < 2.000 ms). ✅
- 500 consultas SQL B-Tree: P99 < 200 ms. ✅
- Evidencias: `docs/evidencias/resultados_pruebas_u2.{json,txt}`.

---

## 5. Cumplimiento de Rúbrica U2 (100 / 100 pts)

15 criterios cubiertos en nivel **Destacado**: metodología Scrumban (2.1.1.1–2.1.1.2),
4+1 completo (2.1.2.3–2.1.2.4), prototipos y UI (2.1.3.5–2.1.3.7), BD estructurada/no
estructurada (2.1.4.8–2.1.4.9), seguridad OWASP/Ley 21.663 (2.1.5.10–2.1.5.12),
pruebas ejecutadas (2.1.6.13–2.1.6.14) y defensa oral (2.1.6.15).

---

## 6. Kanban (GitHub Projects #3)

- **Columnas estrictas:** `Por hacer`, `Haciendo` (WIP = 2), `Terminado`.
- **Profesor NO es validador operativo** (solo evaluador académico externo).
- U1 (issues #14–#18) en `Terminado`. Las tarjetas U2 se crean al retomar U3.
- Tablero: `https://github.com/users/alexispferrada-wq/projects/3`.

---

## 7. Reglas de Trabajo

1. U1 y U2 están **selladas** (hash en manifiesto); no editar sin acuerdo explícito.
2. Un solo punto de verdad de versión; no duplicar documentos entre carpetas.
3. No commitear secretos (`.env`, keys, tokens) ni bases de datos (`*.db`, `*.bundle`).
4. Antes de commit de código: `node tests/run_all_tests.mjs` debe dar 18/18.
5. Kanban: respetar WIP = 2 en `Haciendo`.
6. La pauta oficial de **Unidad 3** no está localizada en disco: **pedirla** antes de generar entregables U3.

---

## 8. Excluidos del entorno (por decisión del alumno)

| Elemento | Motivo |
| :--- | :--- |
| `~/Desktop/SII/` (REDISA, contratos, facturas) | Otra asignatura / datos legales-financieros |
| `~/Desktop/TrackAI-entrega` y resto de TrackAI | Otro proyecto (no forma parte de la tesis) |
| `~/.gemini/antigravity/...` | Historial de la herramienta Antigravity (solo respaldo) |
