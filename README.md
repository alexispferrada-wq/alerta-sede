# Alerta Sede · Proyecto Integrado (TIHV43)

> **✅ Entrega vigente — Evaluación Sumativa 03 (Unidad 3: implementación)**
> Estudiante: Alexis Ferrada Pérez (G08) · Docente Evaluador: Manuel Esteban Rojas Villarroel · Entrega: 15 de diciembre de 2026
>
> **Cómo revisar en 5 minutos:**
> 1. Informe final: [`docs/u3/INFORME_FINAL_SUMATIVA_03_Alerta_Sede.docx`](docs/u3/INFORME_FINAL_SUMATIVA_03_Alerta_Sede.docx) — la Sección 7.1.1 compara lo obtenido vs. lo esperado y declara las brechas.
> 2. Sistema en vivo: panel público <https://parametros.tusitioya.cl> · API <https://alertasede.tusitioya.cl>
> 3. Evidencia QA: [`docs/u3/evidencias/QA_E2E_2026-12-13.md`](docs/u3/evidencias/QA_E2E_2026-12-13.md) · Inventario de microservicios MS-01 a MS-05: [`docs/u3/INVENTARIO_MICROSERVICIOS.md`](docs/u3/INVENTARIO_MICROSERVICIOS.md)
> 4. Despliegue reproducible: `infra/vps/docker-compose.yml` + [`docs/u3/DOCUMENTACION_DESPLIEGUE_VPS.md`](docs/u3/DOCUMENTACION_DESPLIEGUE_VPS.md)
> 5. Tablero Kanban (27/27 en Terminado): <https://github.com/users/alexispferrada-wq/projects/3>
>
> **Tags de cierre:** `u1-u2-sellado` · `u3-cierre-diseno-backend` · `u3-qa-diseno-ux` · `u3-bio-aviso`
>
> **Brechas declaradas (Sección 7.1.1 del informe):** difusión FCM masiva a dispositivos, SSO institucional INACAP y botón de voto comunitario en la app del alumno **no están construidos**; la autorización hoy registra el estado y avisa dentro de la app.
>
> *El contenido histórico de la Unidad 1 más abajo se conserva como trazabilidad del proyecto.*

**Institución:** INACAP Sede Maipú  
**Área Académica:** Tecnologías de Información y Ciberseguridad  
**Carreras:** Analista Programador · Ingeniería en Informática · Ingeniería en Ciberseguridad  
**Asignatura:** Proyecto Integrado (`TIHV43` - Sección `V-FB50-N4-P14-C1/V Maipú FB5`)  
**Evaluación:** Evaluación Sumativa 1 (Unidad 1: *Diagnóstico del Problema Informático*)  
**Docente Evaluador:** Manuel Esteban Rojas Villarroel  
**Estudiante:** Alexis Ferrada Pérez (Grupo `G08`)  
**Fecha de Entrega:** 5 de noviembre de 2026 (Plazo límite: 23:55 hrs)  
**Metodología de Gestión:** Kanban Ágil (GitHub Projects & Issues) + Ingeniería de Software Aumentada  

---

## 💡 El ADN del Proyecto: Ecosistema Multi-Riesgo de Sede Maipú

**Alerta Sede** no es una simple aplicación del clima ni un pluviómetro digital. Es un **sistema integral de alerta temprana y gestión de crisis perimetrales** diseñado específicamente para salvaguardar la integridad y continuidad formativa de más de **4.120 alumnos** y **182 docentes** de INACAP Sede Maipú.

El sistema consolida en tiempo real los **5 Pilares Críticos de Contingencia Urbana** que determinan la viabilidad del traslado seguro hacia la sede:
1. 🌧️ **Lluvias y Eventos Climáticos:** Monitoreo hiperlocal de precipitaciones (46.5 mm acumulados), rachas de viento y anegamiento en accesos clave (Paso bajo nivel Santa Elena y Segunda Transversal).
2. 📢 **Protestas y Manifestaciones:** Monitoreo de desórdenes y bloqueos de calzada en Av. Los Pajaritos, Estación Metro Santiago Bueras y Plaza de Maipú con interrupción de recorridos RED (buses 401 y 506).
3. 🚗 **Accidentes de Tránsito:** Detección de colisiones múltiples en arterias críticas (Autopista Américo Vespucio Sur c/ Pajaritos, Camino a Melipilla) que provocan congestión extrema (>45 min).
4. 📰 **Noticias y Alertas Oficiales:** Integración de alertas de Senapred (Alerta Temprana Amarilla), cortes de suministro eléctrico (Enel) o de agua potable comunal (SMAPA).
5. 👥 **Reportes de Alumnos en Terreno (Crowdsourcing):** Estudiantes y docentes en tránsito reportando con fotografía geolocalizada ("paraderos colapsados", "calles inundadas", "micros que no paran"), validado por la comunidad y el operador.

---

## 🛡️ Gobernanza Institucional: Flujo de Doble Botón (*Four-Eyes Principle*)

Para evitar falsas alarmas, pánico colectivo o suspensiones arbitrarias, el sistema exige el cumplimiento estricto del **Principio de Doble Control** bajo el marco de la **Ley N° 21.663 de Ciberseguridad**:

```text
[ Radar Multi-Riesgo: 🌧️ Lluvia + 📢 Protestas + 🚗 Tránsito + 📰 Noticias + 👥 Alumnos ]
                                      │
                                      ▼
        1.° BOTÓN (Admin de Sede / Operaciones): Determinación Operativa de Crisis
                                      │
                                      ▼ (Estado formal: «Pendiente de Visación»)
        2.° BOTÓN (Vicerrector de Sede): Autorización Directiva Institucional (FaceID)
                                      │
                                      ▼
        [ Notificación Push Inmediata (<2s) a 4.120 Alumnos y Docentes en App INACAP ]
```

---

## 📋 Tablero Kanban de la Etapa I: Diagnóstico del Problema Informático

El proyecto se gestionó mediante un tablero **Kanban con Límites de Trabajo en Progreso (WIP Limits = 2)**, completando al 100% las actividades de la pauta y la rúbrica institucional (100 Puntos):

| # | Tarjeta Kanban (Issue) | Actividad Guía ABPro U1 | Criterios Rúbrica Asociados | Estado |
|---|---|---|---|:---:|
| **#1** | **Problemática y Diagnóstico Causa Raíz:** Formulación de los 5 Porqués, contextualización de Sede Maipú y definición del ADN de 5 pilares multi-riesgo. | Actividades Formativas | 1.1.1.1 (Necesidades TI) | 🟢 **Terminado** |
| **#2** | **Identificación de Antecedentes y Metodología:** Objetivo General y 6 Objetivos Específicos Bloom, alcance (inclusiones/exclusiones), stakeholders, buenas prácticas (ITIL 4, ISO 22301), tendencias TI, matriz de 108 HH netas y costos ($1.890.000 vs $2.079.000). | Actividad 1 | 1.1.1.1, 1.1.1.2, 1.1.1.3 | 🟢 **Terminado** |
| **#3** | **Planificación del Levantamiento de Información:** 3 instrumentos formales (Entrevista a Operaciones, Encuesta a Alumnos, Observación en Terreno) y Cronograma Kanban de 9 Semanas con dependencias. | Actividad 2 | 1.1.4.10, 1.1.4.11 | 🟢 **Terminado** |
| **#4** | **Especificación de Necesidades:** 7 Épicas e Historias de Usuario (HDU-01 a HDU-07) con criterios Gherkin en `HDU_Inacap.xlsx`, 9 Requerimientos Funcionales (RF01-RF09), 8 Requerimientos No Funcionales (RNF01-RNF08 bajo ISO 25010) y Matriz de Trazabilidad RTM. | Actividad 3 | 1.1.2.4, 1.1.2.5, 1.1.2.6, 1.1.3.7, 1.1.3.8, 1.1.3.9 | 🟢 **Terminado** |
| **#5** | **Prototipado Visual de Celulares Completos:** Diseño de mockups fotorrealistas de smartphones completos emulando el dispositivo real (Admin Sede con 1.° Botón, Vicerrector con 2.° Botón FaceID, Alumno con alerta y reporte) y vista panorámica trío. | Actividad 3 | 1.1.2.6 (Aspectos específicos) | 🟢 **Terminado** |
| **#6** | **Metodologías TI y Seguridad:** Comparativa de 4 metodologías (Cascada vs Scrum vs Kanban vs XP), justificación técnica de Kanban e Ingeniería Aumentada, marco legal de ciberseguridad (Ley 21.663, Decreto 7, ISO 27001) y análisis ético ACM/IEEE y Ley 19.628. | Actividad 4 | 1.1.4.10, 1.1.4.11, 1.1.4.12, 1.1.5.13, 1.1.5.14 | 🟢 **Terminado** |
| **#7** | **Defensa Oral y Auditoría de Rúbrica:** Anexo con Banco de 10 Preguntas y Respuestas técnicas para la defensa ante el docente y Matriz de Cumplimiento de 100 Puntos. | Evaluación Sumativa | 1.1.5.15 (Responde Preguntas) | 🟢 **Terminado** |
| **#8** | **Empaquetamiento Oficial de Entrega:** Empaquetado institucional en `ENTREGA_FINAL_SUMATIVA_01/` con nomenclatura oficial `Ferrada_Perez_FB5.zip`. | Entrega Moodle/AAI | Formato Institucional | 🟢 **Terminado** |

---

## 🎯 Alineación Tridimensional de Ingeniería (OE ➔ HDU ➔ RF ➔ RNF)

El proyecto vincula de forma biunívoca los Objetivos Específicos con los Requerimientos Funcionales y No Funcionales:

* **OE 1 (Autenticación RBAC y RUT Institucional):**  
  ➔ **HDU-01** | **RF01** (Identificación RBAC) | **RNF03** (Cifrado TLS 1.3/AES) | **RNF04** (Privacidad RUT bajo Ley 19.628)
* **OE 2 (Ingesta Multi-Riesgo 5 Pilares y Semáforo):**  
  ➔ **HDU-02** | **RF02** (Ingesta Multi-Riesgo) | **RF03** (Semáforo Verde/Amarillo/Rojo) | **RNF06** (Fiabilidad 99.5% y Caché Fallback)
* **OE 3 (Gobernanza y Escalamiento con Doble Botón):**  
  ➔ **HDU-03, HDU-04** | **RF04** (1.° Botón Operaciones) | **RF05** (2.° Botón FaceID) | **RF09** (Auditoría SHA-256 Ley 21.663) | **RNF05** (Regla de los 2 Clics)
* **OE 4 (Difusión Masiva Push de Baja Latencia):**  
  ➔ **HDU-05** | **RF06** (Push Masivo Certificado) | **RNF01** (Latencia < 2.0s para 4.120 dispositivos) | **RNF02** (Concurrencia de 4.500 usuarios)
* **OE 5 (Red Colaborativa de Alumnos y Feed en Tiempo Real):**  
  ➔ **HDU-06** | **RF07** (Feed Filtrable) | **RF08** (Reporte con Foto y GPS) | **RNF04** (Limpieza EXIF) | **RNF08** (Compatibilidad iOS/Android)
* **OE 6 (Gestión del Ciclo de Vida y Productividad Técnica):**  
  ➔ **HDU-07** | **RF09** (Trazabilidad) | **RNF07** (Clean Architecture y Mantenibilidad) | **108 HH netas** ($1.728.000 CLP vs $2.079.000 presupuesto)

---

## 📂 Estructura del Repositorio y Paquetes de Entrega

```text
alerta-sede/
├── README.md                                  # Tablero Kanban oficial y especificación de ingeniería
├── ENTREGA_FINAL_SUMATIVA_01/                 # PAQUETES COMPRIMIDOS LISTOS PARA SUBIR A MOODLE/AAI
│   ├── Ferrada_Perez_FB5.zip                  # Archivo comprimido oficial para la entrega
│   ├── Ferrada_Perez_FB5.rar                  # Copia con extensión .rar por compatibilidad
│   ├── Ferrada_G08_FB5.zip                    # Copia con identificación de Grupo G08
│   ├── Informe_Diagnostico_Sumativa_01_Alexis_Ferrada.docx # Informe Word oficial editable
│   └── HDU_Inacap.xlsx                        # Planilla oficial de Historias de Usuario
└── docs/                                      # Documentación técnica de respaldo y fuentes
    ├── INFORME_DIAGNOSTICO_U1_ALERTA_SEDE.md  # Especificación exhaustiva en Markdown (APA 7)
    ├── Informe_Diagnostico_U1_Alerta_Sede_FINAL.docx # Copia maestra Word
    ├── Formato_propuesto_sumativa 01_2026.docx# Plantilla base institucional INACAP
    ├── TIHV43_GUÍA_ABPRO_U1.docx              # Guía de evaluación de la Unidad 1
    ├── TIHV43_GLOSARIO.pdf                    # Glosario técnico
    ├── Simulador_App_Movil_Alerta_Sede.html   # Simulador interactivo completo de presentación
    └── img/                                   # Mockups móviles de alta definición (teléfonos completos)
        ├── phone1_admin.png                   # Vista completa: Admin Sede (Consola 5 pilares + 1.° Botón)
        ├── phone2_vicerrector.png             # Vista completa: Vicerrector («Modo Dirección» + FaceID)
        ├── phone3_student.png                 # Vista completa: Alumno (Alerta oficial + Feed + Reporte)
        └── phone_trio_escalamiento.png        # Mockup panorámico de presentación (Paso 1 -> Paso 2 -> Paso 3)
```

---

## 🎓 Verificación ante la Comisión Evaluadora
* **Rúbrica Institucional:** 15 criterios cubiertos al nivel **Destacado (100 Puntos / Nota 7.0)**.
* **Trazabilidad de Requerimientos:** Matriz RTM tridimensional en Sección 3.e.1.
* **Defensa Oral:** Banco de 10 preguntas y respuestas técnicas preparado en Anexo 1 del informe.
