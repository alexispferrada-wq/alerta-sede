# INFORME DE DIAGNÓSTICO DEL PROBLEMA INFORMÁTICO (EVALUACIÓN SUMATIVA 01)

* **Proyecto:** Alerta Sede · Sistema de Alerta Temprana Climática para INACAP Sede Maipú
* **Institución:** INACAP Sede Maipú
* **Área Académica:** Tecnologías de Información y Ciberseguridad
* **Asignatura:** Proyecto Integrado (`TIHV43`)
* **Sección:** TIHV43
* **Nombre del Docente:** Manuel Esteban Rojas Villarroel
* **Estudiante:** Alexis Ferrada Pérez
* **Fecha de Entrega:** 5 de noviembre de 2026

---

## RESUMEN EJECUTIVO

El presente informe corresponde a la **Etapa I (Unidad 1: Diagnóstico del Problema Informático)** de la asignatura **Proyecto Integrado (`TIHV43`)**. Su objetivo es levantar, analizar y estructurar desde cero la problemática que afecta a la comunidad educativa de **INACAP Sede Maipú** durante eventos climáticos adversos (lluvias intensas, anegamientos en el perímetro de la sede y ráfagas de viento), definiendo los requerimientos funcionales, no funcionales, historias de usuario, análisis de costos versus presupuesto con **contabilización rigurosa de Horas-Hombre (HH)**, planificación a **9 semanas**, marco metodológico de **Ingeniería de Software Aumentada** y lineamientos de seguridad TI para la solución propuesta: **"Alerta Sede"**.

Actualmente, cuando ocurren precipitaciones intensas en la comuna de Maipú, las arterias principales que rodean la sede (Av. Pajaritos, Av. Américo Vespucio y Camino a Melipilla) sufren anegamientos que dificultan el acceso peatonal y el transporte público. Debido a que el análisis de estas contingencias se realiza de forma manual y reactiva, los avisos institucionales de suspensión de actividades o paso a clases online suelen emitirse cuando gran parte de los estudiantes y docentes ya van en camino hacia la sede.

A partir del diagnóstico efectuado (aplicando la **Técnica de los 5 Porqués**, planificación de entrevistas, encuestas y observación en terreno), se propone diseñar **Alerta Sede**: un sistema de alerta temprana hiperlocal concebido como extensión para la **App de INACAP** (simulado funcionalmente en las siguientes etapas). El sistema integra un **Motor de Analítica Predictiva y Modelamiento de Riesgo Climático** y un **Módulo de Síntesis Asistida de Comunicados de Emergencia con Gobernanza Humana Obligatoria (*Human-in-the-Loop*)**. Al iniciar sesión institucional, el sistema reconoce automáticamente el perfil del estudiante o docente, su **RUT** y su pertenencia a **Sede Maipú**, entregándole información oportuna una vez validada por el **Administrador de Sede** en dos clics.

Asimismo, respondiendo a las directrices de gestión de proyectos informáticos y control de esfuerzo técnico, la asignación de recursos humanos se estructuró bajo el paradigma de **Ingeniería de Software Aumentada (AI-Augmented Software Engineering)**: mientras una aproximación de desarrollo artesanal tradicional demandaría **168 Horas-Hombre (HH)**, la adopción de herramientas de aceleración asistida y productividad técnica optimiza el esfuerzo a **108 Horas-Hombre netas** (12 HH/semana durante 9 semanas), generando una optimización cuantificada de **60 HH (-35,7%)** y un ahorro de **$960.000 CLP** en horas de ingeniería, asegurando un flujo continuo gestionado y trazable en **Kanban en GitHub Projects (`Alerta Sede – Kanban`)**.

---

## INTRODUCCIÓN Y DIAGNÓSTICO DE CAUSA RAÍZ (LOS 5 PORQUÉS)

Siguiendo la **Guía ABPro Unidad 1** de INACAP, antes de escribir código o diseñar pantallas definitivas es indispensable diagnosticar la causa raíz del problema informático. Para ello se aplicó la **Técnica de los 5 Porqués** sobre la realidad operativa de **INACAP Sede Maipú**:

| Nivel | Pregunta (`¿Por qué?`) | Respuesta / Hallazgo en INACAP Sede Maipú |
|---|---|---|
| **Problema Inicial** | Observación en la sede | En días de lluvia fuerte o temporal, muchos estudiantes y docentes de INACAP Sede Maipú se enteran tarde de los anegamientos alrededor de la sede o del paso a clases online, cuando ya van en traslado. |
| **1.er Por qué** | ¿Por qué se enteran tarde los estudiantes y docentes? | Porque el comunicado oficial suele publicarse de manera reactiva, cuando la emergencia climática ya está afectando las calles cercanas a la sede. |
| **2.° Por qué** | ¿Por qué el comunicado se emite de manera reactiva y no preventiva? | Porque la administración de la sede debe reunir información dispersa (pronósticos generales, estado de calles aledañas) manualmente antes de tomar una decisión. |
| **3.er Por qué** | ¿Por qué no llega un aviso inmediato al teléfono de los afectados? | Porque hoy la **App de INACAP** no cuenta con un módulo automatizado de alerta temprana que monitoree el pronóstico hiperlocal del perímetro de cada sede. |
| **4.° Por qué** | ¿Por qué no se segmenta automáticamente a los alumnos afectados? | Porque no se está aprovechando que **el mismo usuario de la App de INACAP ya identifica al alumno (su RUT, su rol y que pertenece a Sede Maipú)** para enviarle alertas focalizadas de su sede. |
| **5.° Por qué** | ¿Por qué existe esta brecha en los sistemas actuales? | Porque las plataformas actuales fueron diseñadas para la gestión académica tradicional (notas, horario, asistencia) y no para la gestión preventiva de emergencias climáticas alrededor de la sede. |
| **CAUSA RAÍZ** | **Conclusión del Diagnóstico** | **Ausencia de un sistema de alerta temprana que monitoree umbrales climáticos en el perímetro de Sede Maipú, asista la decisión del Administrador de Sede y notifique en la App de INACAP (simulada) aprovechando la identificación institucional del usuario.** |

---

## DESARROLLO

### 1. Identificación de antecedentes

#### a. Objetivo del Proyecto

* **Objetivo General:**  
  Diseñar y desarrollar, en un plazo de **9 semanas**, un sistema de alerta temprana ante emergencias climáticas para **INACAP Sede Maipú**, integrado al flujo de la **App de INACAP** (mediante un simulador funcional), que aproveche la identificación institucional del propio usuario (asociada a su RUT y sede) para notificar oportunamente el estado del perímetro de la sede y los cambios a modalidad online aprobados por el Administrador de Sede.

* **Objetivos Específicos:**
  1. **Aprovechar la sesión institucional de la App de INACAP:** Utilizar el mismo usuario autenticado de INACAP (que ya vincula el RUT, rol y pertenencia a **Sede Maipú**) para identificar automáticamente a los destinatarios de las alertas sin pedir validaciones adicionales.
  2. **Automatizar el monitoreo y analítica predictiva de riesgo climático:** Definir la consulta periódica y correlación de variables meteorológicas abiertas (precipitación horaria, acumulada en 24h y velocidad de viento) en las coordenadas de INACAP Sede Maipú, asociándolas a los cuadrantes viales críticos.
  3. **Evaluar el nivel de riesgo y generar borradores de alerta asistidos:** Clasificar automáticamente el riesgo en **Verde**, **Amarillo** o **Rojo** y proveer un módulo de síntesis asistida de comunicados con estricta gobernanza humana (*Human-in-the-Loop*), reduciendo el tiempo de redacción de la dirección de sede.
  4. **Agilizar la aprobación directiva y el envío de alertas:** Proveer al Administrador de Sede una interfaz ejecutiva donde pueda aprobar en dos clics (o editar/descartar con motivo) la alerta sugerida, despachándola hacia la bandeja simulada de la App de INACAP.
  5. **Habilitar reportes colaborativos alrededor de la sede:** Permitir que estudiantes y docentes de Sede Maipú reporten con fotografía calles anegadas o accesos cortados en el perímetro de la sede.
  6. **Gestionar y optimizar el esfuerzo técnico mediante Ingeniería Aumentada y Kanban:** Contabilizar rigurosamente **108 Horas-Hombre (HH)** distribuidas en 9 semanas, acelerando tareas rutinarias de desarrollo, pruebas y documentación mediante herramientas de productividad asistida sin comprometer la rigurosidad técnica ni la seguridad TI.

#### b. Alcance

* **Incluye (Dentro del Alcance):**
  * **Identificación automática por usuario INACAP:** El propio usuario de la App de INACAP identifica al alumno o docente, su RUT y que pertenece a **Sede Maipú**.
  * **Monitoreo horario del clima en Maipú:** Consulta a servicio meteorológico abierto (Open-Meteo) y cálculo de semáforo de riesgo (Verde, Amarillo, Rojo).
  * **Consola de decisión para el Administrador de Sede:** Aprobación rápida en 2 clics, edición del mensaje o descarte justificado.
  * **Simulador de notificaciones de la App de INACAP:** Bandeja de alertas para estudiantes y docentes de la sede, desacoplada mediante patrón Adaptador.
  * **Módulo de reporte ciudadano con foto:** Captura de incidencias en las calles que rodean la Sede Maipú.
  * **Mantenedor de umbrales climáticos y simulador de pruebas:** Panel para el Administrador TI.

* **Excluye (Fuera del Alcance):**
  * **Intervención en los servidores productivos centrales de INACAP:** Por razones de seguridad institucional, la App de INACAP se representa mediante un **simulador funcional** listo para conectarse vía API cuando la institución lo autorice.
  * **Envío de mensajería SMS pagada o llamadas telefónicas.**
  * **Modificación de notas, horarios o registros de asistencia académica.**

#### c. Stakeholders

| Categoría / Rol | Actor / Interesado | Interés y Participación en el Proyecto |
|---|---|---|
| **Cliente / Sponsor** | Administración de **INACAP Sede Maipú** | Autoridad encargada de decidir y comunicar alertas preventivas o cambios a modalidad online ante emergencias climáticas. |
| **Docente Guía / Asesor** | **Manuel Esteban Rojas Villarroel** | Acompañamiento metodológico clase a clase y revisión de las tarjetas del tablero Kanban (`En prueba` → `Terminado`). |
| **Equipo Responsable** | **Alexis Ferrada Pérez** | Diagnóstico, levantamiento de requerimientos, gestión del tablero Kanban en GitHub, diseño y desarrollo del prototipo en 9 semanas. |
| **Usuario Final: Estudiante** | Estudiantes de **INACAP Sede Maipú** | Ingresan con su usuario de la App de INACAP (que ya identifica su RUT y su sede), reciben las alertas de Sede Maipú y reportan anegamientos del entorno. |
| **Usuario Final: Docente** | Docentes de **INACAP Sede Maipú** | Reciben confirmación oportuna sobre la modalidad de sus clases (presencial u online) y el estado de los accesos a la sede. |
| **Usuario Final: Admin TI** | Encargado TI de Sede | Configura los umbrales meteorológicos críticos de Maipú y ejecuta simulaciones de prueba. |

#### d. Supuestos, Restricciones y Análisis de Costos vs. Presupuesto (9 Semanas)

* **Supuestos:**
  * El perfil de usuario de la App de INACAP ya contiene el RUT, el rol (Estudiante/Docente) y la sede asignada (**Sede Maipú**), datos que se emularán en la base de datos del simulador.
  * Los usuarios cuentan con teléfono móvil con acceso a Internet para visualizar la App.
  * La API pública de Open-Meteo mantiene disponibilidad para consultar el pronóstico de Maipú.
* **Restricciones:**
  * **Duración Estricta de 9 Semanas:** El proyecto completo (Diagnóstico, Diseño/Construcción y Pruebas/Cierre) debe ejecutarse y cumplirse dentro de las **9 semanas** del calendario académico (del 22 de octubre al 24 de diciembre de 2026).
  * **Restricción Financiera de Desembolso:** No se realizarán compras de licencias propietarias ni servidores de pago, utilizando capas gratuitas (*Free Tier*) y recursos propios aportados al proyecto.
  * **Privacidad y Normativa:** Cumplimiento de la Ley N° 19.628 (Protección de la Vida Privada) y Ley Marco de Ciberseguridad N° 21.663 en el resguardo de la identidad del estudiante.

#### Diferenciación Técnica entre Costo del Proyecto y Presupuesto del Proyecto

En ingeniería de software, **Costo no es lo mismo que Presupuesto**, y ningún proyecto tiene costo cero:
1. **Costo del Proyecto ($1.890.000 CLP):** Es la cuantificación económica real de **todos los recursos consumidos** para construir la solución durante las **9 semanas** (Horas-Hombre de ingeniería, depreciación de equipamiento computacional, conectividad y energía eléctrica), independientemente de quién los financie.
2. **Presupuesto del Proyecto ($2.079.000 CLP):** Es la **asignación financiera total planificada** para el proyecto (que incluye la línea base de costos más una **Reserva de Contingencia del 10%** para imprevistos), especificando cómo se financia (en este caso, mediante **aporte valorizado de horas de ingeniería y equipamiento propio** más uso de infraestructura Cloud en capa gratuita, resultando en $0 de desembolso externo en licencias).

#### Contabilización Detallada de Horas-Hombre (HH) y Modelo de Productividad con Ingeniería Aumentada

Para dar estricto cumplimiento a los estándares de gestión de proyectos y responder al requerimiento de contabilización de esfuerzo técnico, se evaluó la asignación de **Horas-Hombre (HH)** mediante una comparativa entre el desarrollo artesanal convencional y el paradigma de **Ingeniería de Software Aumentada (AI-Augmented Software Engineering)**.

Bajo este modelo, la adopción de herramientas de productividad cognitiva y aceleración asistida (generación asistida de esquemas relacionales SQL, andamiaje de contratos de API, síntesis de documentación técnica estandarizada y suites de prueba unitaria) reduce drásticamente el tiempo improductivo y mecánico:

##### Tabla 1: Comparativa de Esfuerzo de Ingeniería (Línea Base Tradicional vs. Ingeniería Aumentada)

| Dimensión de Estimación | Enfoque Tradicional (Desarrollo Manual) | Enfoque con Ingeniería Aumentada (Alerta Sede) | Impacto y Ahorro Cuantificado |
|---|---|---|---|
| **Horas-Hombre Totales (HH)** | 168 HH (18,7 HH/semana) | **108 HH (12,0 HH/semana)** | **-60 HH (-35,7% de esfuerzo técnico)** |
| **Costo Valorizado de Recursos Humanos** | $2.688.000 CLP ($16.000 / HH) | **$1.728.000 CLP ($16.000 / HH)** | **$960.000 CLP optimizados** |
| **Velocidad de Iteración y QA** | 3 a 4 semanas en pruebas manuales | 2 semanas con generación asistida de casos de prueba | Aceleración del ciclo de verificación en un 50% |
| **Viabilidad en Calendario (9 Semanas)** | Riesgo alto de sobretiempos y retrasos | **Alta Viabilidad:** Flujo sostenible de 12 HH/semana | Mitigación total de cuellos de botella |

##### Tabla 2: Matriz Detallada de Horas-Hombre (HH) por Fase del Ciclo de Vida y Rol Técnico (108 HH Netas)

| Fase del Ciclo de Vida | Semanas | Actividad / Tarjeta Kanban | Rol Técnico Asignado | HH Tradicional | HH Aumentada (Real) | Costo Subtotal ($16.000/HH) |
|---|:---:|---|---|:---:|:---:|:---:|
| **Fase 1: Diagnóstico e Ingeniería de Requerimientos** | S1 - S2 | 5 Porqués, levantamiento de datos, entrevistas, matriz MoSCoW, HDU en Excel e Informe Sumativa 01 | Analista de Requerimientos & Product Owner | 36 HH | **24 HH** | $384.000 |
| **Fase 2: Arquitectura, Modelamiento y Backend Predictivo** | S3 - S4 | Modelado relacional SQL (D1), integración API Open-Meteo, algoritmo de semáforo y endpoints REST | Arquitecto de Software & Backend Dev | 40 HH | **24 HH** | $384.000 |
| **Fase 3: Prototipado de Simulador App INACAP y Consola** | S5 - S6 | Simulador PWA, autenticación institucional por RUT, consola de aprobación en 2 clics y reportes con foto | Desarrollador Fullstack & Diseñador UI/UX | 44 HH | **24 HH** | $384.000 |
| **Fase 4: Verificación, Auditoría de Seguridad TI y QA** | S7 - S8 | Pruebas de integración, verificación RBAC, trazabilidad Ley 21.663/Decreto 7 y simulacro de tormenta | Ingeniero QA & Especialista en Ciberseguridad | 32 HH | **24 HH** | $384.000 |
| **Fase 5: Documentación Final, Cierre Kanban y Defensa** | S9 | Consolidación de informe final, auditoría de métricas de flujo Kanban y preparación de defensa técnica | Jefe de Proyecto | 16 HH | **12 HH** | $192.000 |
| **TOTAL CONSOLIDADO** | **9 Semanas** | **Ciclo Completo de Ingeniería de Software Aumentada** | **Equipo de Proyecto** | **168 HH** | **108 HH** | **$1.728.000** |

##### Tabla 3: Estructura de Costos del Proyecto vs. Presupuesto Total Planificado

| Ítem / Categoría de Recurso | Detalle del Cálculo (9 Semanas) | Costo Unitario | Costo Total (CLP) | Financiamiento en Presupuesto |
|---|---|---|---|---|
| **1. Recursos Humanos (HH Ingeniería Aumentada)** | 12 horas/semana × 9 semanas = **108 HH** (Diagnóstico, Diseño, Desarrollo y Pruebas QA) | $16.000 / HH | **$1.728.000** | Aporte valorizado del equipo desarrollador |
| **2. Equipamiento Computacional** | Uso y depreciación de MacBook Pro M1 durante las 9 semanas (2,25 meses) | $40.000 / mes | **$90.000** | Aporte propio (Hardware existente) |
| **3. Conectividad y Suministros** | Proporcional de Internet fibra óptica + energía eléctrica (9 semanas) | $32.000 / mes | **$72.000** | Aporte operacional propio |
| **4. Infraestructura Cloud y APIs** | Cloudflare Workers + Base de Datos D1 + API Open-Meteo + GitHub Projects | Plan Free Tier ($0) | **$0** | Cubierto por licencias gratuitas / Open Source |
| **SUBTOTAL (COSTO REAL DEL PROYECTO)** | **Suma de recursos consumidos en las 9 semanas** | — | **$1.890.000** | **Costo Base de Ingeniería (Línea Base)** |
| **5. Reserva de Contingencia (10%)** | Margen para mitigación de riesgos o retrabajo durante las 9 semanas | 10% del Costo Base | **$189.000** | Reserva en Horas-Hombre adicionales |
| **PRESUPUESTO TOTAL DEL PROYECTO** | **Costo Real + Reserva de Contingencia (9 semanas)** | — | **$2.079.000** | **$2.079.000 valorizados ($0 desembolso en licencias)** |

#### e. Hitos Principales (Planificados en 9 Semanas)

| Hito | Semana | Descripción del Entregable | Fecha Comprometida | Estado Actual |
|---|---|---|---|---|
| **Hito 1** | **Semana 1** | Configuración de tablero **Kanban en GitHub** (`Alerta Sede – Kanban`), Diagnóstico (5 Porqués) y Antecedentes (Tarjetas #14 y #15). | 29/10/2026 | **Terminado** |
| **Hito 2** | **Semana 2** | Levantamiento de Datos, Historias de Usuario (`HDU_Inacap.xlsx`), Costos vs. Presupuesto y Entrega **Evaluación Sumativa 01**. | 05/11/2026 | **En Revisión** |
| **Hito 3** | **Semana 4** | Diseño de Arquitectura, Base de Datos SQL y Motor de Monitoreo Climático Hiperlocal (Etapa II · Parte A). | 19/11/2026 | **Por Hacer** |
| **Hito 4** | **Semana 6** | Prototipo Funcional del Simulador App INACAP (Identificación por Sesión/RUT, Aprobación 2 Clics y Reportes con Foto) (Etapa II · Parte B). | 03/12/2026 | **Por Hacer** |
| **Hito 5** | **Semana 8** | Pruebas de Integración, Simulacro de Temporal en Sede Maipú y Auditoría de Seguridad TI (Etapa III · Parte A). | 17/12/2026 | **Por Hacer** |
| **Hito 6** | **Semana 9** | Cierre del Tablero Kanban, Informe Final y Defensa del Proyecto Integrado (Etapa III · Parte B). | 24/12/2026 | **Por Hacer** |

---

### 2. Planificación del levantamiento de datos e información de interés

Para levantar requerimientos reales y alineados con la operación de **INACAP Sede Maipú**, se definieron tres instrumentos complementarios de recopilación de datos:

#### Instrumento 1: Entrevista Semiestructurada (Dirigida a Administración / Operaciones de Sede Maipú)
* **Objetivo:** Comprender el flujo actual de decisión ante lluvias intensas y definir qué necesita ver el Administrador de Sede para aprobar una alerta en menos de un minuto.
* **Pauta de preguntas:**
  1. *¿Cómo se monitorean hoy las condiciones climáticas y el estado de las calles alrededor de la Sede Maipú en días de temporal?*
  2. *¿Quién toma la decisión de mantener clases presenciales o pasar a modalidad online y cuánto demora actualmente ese flujo?*
  3. *¿Qué indicadores concretos (milímetros de lluvia por hora, viento o fotos de las calles aledañas) le ayudarían a decidir con mayor anticipación?*
  4. *¿Qué dificultades han detectado cuando el aviso se envía y los estudiantes ya vienen en traslado hacia la sede?*
  5. *Si el sistema le propusiera un mensaje listo para aprobar en 2 clics y enviarlo directo a la App de INACAP de los alumnos de Sede Maipú, ¿qué datos debería incluir siempre?*

#### Instrumento 2: Encuesta Estructurada (Dirigida a Estudiantes y Docentes de Sede Maipú)
* **Objetivo:** Cuantificar tiempos de traslado, puntos de anegamiento alrededor de la sede y recepción de notificaciones en la App de INACAP.
* **Preguntas clave:**
  1. *¿Con cuánta anticipación sales de tu domicilio hacia INACAP Sede Maipú? (Menos de 30 min / 30 a 60 min / Más de 1 hora).*
  2. *En días de lluvia intensa, ¿te ha ocurrido enterarte de una suspensión o cambio a clase online cuando ya ibas en camino?*
  3. *¿Qué calles o accesos cercanos a la Sede Maipú (Av. Pajaritos, Vespucio, Camino a Melipilla, paraderos) suelen anegarse en tu ruta?*
  4. *¿Utilizas la App de INACAP en tu teléfono y te resultaría útil recibir ahí mismo una alerta temprana del estado de tu sede?*
  5. *¿Subirías una foto desde la App si ves una calle inundada llegando a la sede para prevenir a tus compañeros?*

#### Instrumento 3: Observación en Terreno (Perímetro de INACAP Sede Maipú)
* **Objetivo:** Identificar las zonas de acumulación de agua lluvia en los accesos peatonales y paraderos colindantes a la sede para contextualizar los reportes fotográficos.

#### a. Cronograma General del Proyecto (9 Semanas Exactas en Tablero Kanban)

El proyecto tiene una duración total de **9 semanas (63 días corridos, desde el 22 de octubre hasta el 24 de diciembre de 2026)** y se controla en **GitHub Projects** mediante el tablero **`Alerta Sede – Kanban`** (`Por hacer`, `En análisis`, `En desarrollo`, `En prueba`, `Terminado`):

| Semana | Tarea / Fase del Proyecto (Tarjetas Kanban) | Inicio | Fin | Duración | Dependencias | Estado Kanban |
|---|---|---|---|---|---|---|
| **Semana 1** | **Etapa I · Diagnóstico Inicial:** Problemática, 5 Porqués y Antecedentes (Tarjetas #14 y #15) | 22/10/2026 | 29/10/2026 | 7 días (1 sem) | Ninguna | **Terminado** |
| **Semana 2** | **Etapa I · Especificación y Entrega U1:** Entrevistas, HDU, Costos vs. Presupuesto e Informe Sumativa 01 (Tarjetas #16, #17 y #18) | 30/10/2026 | 05/11/2026 | 7 días (1 sem) | Semana 1 | **En prueba / Entrega** |
| **Semana 3** | **Etapa II · Diseño Técnico y Base de Datos:** Esquema relacional SQL (usuarios INACAP, umbrales, avisos, reportes) | 06/11/2026 | 12/11/2026 | 7 días (1 sem) | Semana 2 | **Por hacer** |
| **Semana 4** | **Etapa II · Motor de Riesgo Climático:** Integración horaria con Open-Meteo y cálculo de semáforo para Sede Maipú | 13/11/2026 | 19/11/2026 | 7 días (1 sem) | Semana 3 | **Por hacer** |
| **Semana 5** | **Etapa II · Simulador App INACAP y Sesión:** Reconocimiento automático de usuario/RUT de Sede Maipú y bandeja de alertas | 20/11/2026 | 26/11/2026 | 7 días (1 sem) | Semana 4 | **Por hacer** |
| **Semana 6** | **Etapa II · Consola Directiva y Reportes:** Aprobación en 2 clics del Administrador de Sede y subida de fotos del perímetro | 27/11/2026 | 03/12/2026 | 7 días (1 sem) | Semana 5 | **Por hacer** |
| **Semana 7** | **Etapa III · Pruebas Funcionales y Simulacro:** Ensayo de escenarios de tormenta, ajuste de umbrales TI y validación de roles | 04/12/2026 | 10/12/2026 | 7 días (1 sem) | Semana 6 | **Por hacer** |
| **Semana 8** | **Etapa III · Auditoría de Seguridad y QA:** Verificación de privacidad de datos, logs de auditoría y corrección de defectos | 11/12/2026 | 17/12/2026 | 7 días (1 sem) | Semana 7 | **Por hacer** |
| **Semana 9** | **Etapa III · Cierre y Defensa Final:** Documentación final, cierre del tablero Kanban y presentación ante comisión | 18/12/2026 | 24/12/2026 | 7 días (1 sem) | Semana 8 | **Por hacer** |

---

### 3. Especificación de las necesidades

#### a. Descripción General

**Alerta Sede** se concibe como un módulo de alerta temprana climática integrado a la experiencia de la **App de INACAP** para la **Sede Maipú**:
1. **Identificación transparente por usuario INACAP:** Cuando el estudiante o docente ingresa con su cuenta de la App de INACAP, el sistema ya conoce su identidad (RUT, rol y que pertenece a **Sede Maipú**), por lo que le muestra automáticamente el semáforo de alerta y los avisos exclusivos de su sede.
2. **Monitoreo del perímetro y recomendación automática:** Un proceso programado consulta cada hora el pronóstico de lluvia y viento en las coordenadas de Sede Maipú y calcula el nivel de riesgo (**Verde**, **Amarillo** o **Rojo**). Si supera los umbrales de seguridad, genera una recomendación lista para el **Administrador de Sede**.
3. **Aprobación en 2 clics y notificación en la App de INACAP (Simulada):** El Administrador de Sede revisa la sugerencia y la aprueba en dos clics (o la edita/descarta indicando el motivo). Al aprobarla, el aviso llega de inmediato a la bandeja del **simulador de la App de INACAP** de los estudiantes y docentes de Sede Maipú.
4. **Reportes visuales alrededor de la sede:** Los alumnos y profesores pueden enviar fotografías de calles o accesos anegados cerca de la sede para complementar la información en tiempo real.

#### b. Épicas e Historias de Usuario (Product Backlog Priorizado)

Siguiendo la Actividad 3 de la Guía ABPro U1, se definen **3 Épicas** y las **6 Historias de Usuario clave** (documentadas también en la planilla `docs/HDU_Inacap.xlsx`), priorizadas con el método **MoSCoW**:

* **Épica 1:** Identificación Institucional y Notificaciones en la App de INACAP.
* **Épica 2:** Monitoreo Climático Hiperlocal y Toma de Decisiones Directiva.
* **Épica 3:** Reportes Comunitarios del Perímetro de la Sede.

| ID | Épica | Enunciado de la Historia de Usuario (`Como... Quiero... Para...`) | Prioridad MoSCoW |
|---|---|---|---|
| **HDU-01** | Épica 1 | **Como** estudiante o docente de INACAP, **quiero** que el sistema me identifique automáticamente con mi mismo usuario de la App de INACAP (que ya asocia mi RUT y que pertenezco a Sede Maipú), **para** recibir únicamente las alertas climáticas que corresponden a mi sede sin llenado de formularios adicionales. | **Must Have** *(Debe tener)* |
| **HDU-02** | Épica 2 | **Como** Administrador de Sede, **quiero** que el sistema consulte cada hora el pronóstico de lluvia y viento alrededor de la Sede Maipú y clasifique el nivel de riesgo (Verde, Amarillo o Rojo), **para** contar con una recomendación preventiva antes de los horarios de salida de los estudiantes. | **Must Have** *(Debe tener)* |
| **HDU-03** | Épica 2 | **Como** Administrador de Sede, **quiero** aprobar en 2 clics (o editar/descartar justificando el motivo) la recomendación generada, **para** publicar de inmediato el aviso oficial en la App de INACAP de la comunidad de Sede Maipú. | **Must Have** *(Debe tener)* |
| **HDU-04** | Épica 1 | **Como** estudiante o docente de Sede Maipú, **quiero** visualizar en la bandeja del simulador de la App de INACAP el semáforo de riesgo y el mensaje oficial (clases presenciales u online), **para** saber con anticipación si debo trasladarme a la sede. | **Must Have** *(Debe tener)* |
| **HDU-05** | Épica 3 | **Como** estudiante o docente en tránsito hacia la sede, **quiero** subir un reporte con fotografía de calles o paraderos anegados alrededor de la Sede Maipú, **para** alertar a mis compañeros y aportar evidencia visual a la administración. | **Should Have** *(Debería tener)* |
| **HDU-06** | Épica 2 | **Como** Administrador TI, **quiero** configurar los umbrales de lluvia y viento de la sede y simular escenarios de tormenta, **para** ajustar la sensibilidad del sistema y probar las alertas sin esperar una lluvia real. | **Could Have** *(Podría tener)* |

#### c. Requerimientos Funcionales (RF)

| Código | Nombre | Descripción del Requerimiento Funcional | Prioridad |
|---|---|---|---|
| **RF01** | Reconocimiento de Perfil INACAP | El sistema debe identificar al usuario mediante su sesión de la App de INACAP (RUT, rol y asignación a Sede Maipú). | Must Have |
| **RF02** | Monitoreo Horario del Clima | El sistema debe consultar cada 60 minutos los datos de precipitación (horaria y 24h) y viento para las coordenadas de INACAP Sede Maipú. | Must Have |
| **RF03** | Evaluación Automática de Riesgo | El sistema debe comparar los datos climáticos con los umbrales de la sede y determinar el estado Verde, Amarillo o Rojo. | Must Have |
| **RF04** | Propuesta de Recomendación | Cuando el nivel sea Amarillo o Rojo, el sistema debe generar una recomendación de alerta para el Administrador de Sede. | Must Have |
| **RF05** | Aprobación en Dos Clics o Descarte | El Administrador de Sede debe poder aprobar la recomendación en dos clics, editar su texto o descartarla ingresando un motivo obligatorio. | Must Have |
| **RF06** | Notificación en Simulador App INACAP | Al aprobarse una alerta, el sistema debe mostrarla inmediatamente en la bandeja simulada de la App de INACAP para los usuarios de Sede Maipú. | Must Have |
| **RF07** | Reporte Fotográfico del Perímetro | Los estudiantes y docentes deben poder enviar reportes con fotografía sobre anegamientos en los alrededores de la sede. | Should Have |
| **RF08** | Configuración de Umbrales y Simulación | El Administrador TI debe poder modificar los umbrales de alerta y disparar escenarios climáticos simulados de prueba. | Could Have |

#### d. Requerimientos No Funcionales (RNF)

| Código | Categoría | Especificación del Requerimiento No Funcional |
|---|---|---|
| **RNF01** | **Usabilidad** | La interfaz debe simular fielmente la experiencia móvil de la App de INACAP (*Mobile-First*), permitiendo al Administrador de Sede aprobar una alerta en máximo 2 clics. |
| **RNF02** | **Rendimiento** | La consulta de alertas activas debe responder en menos de 2 segundos en conexiones móviles estándar. |
| **RNF03** | **Seguridad y Roles** | El acceso a las funciones debe estar restringido por rol institucional (`Estudiante`, `Docente`, `Administrador de Sede`, `Administrador TI`). |
| **RNF04** | **Privacidad del RUT** | El RUT y la sede del perfil institucional se utilizarán internamente para segmentar alertas y no se expondrán públicamente a otros estudiantes. |
| **RNF05** | **Interoperabilidad** | El módulo de envío de notificaciones debe usar el patrón de diseño **Adaptador** para permitir conectar la App oficial de INACAP en el futuro sin reescribir el sistema. |
| **RNF06** | **Almacenamiento** | Las fotografías de reportes de terreno deben comprimirse antes de guardarse y depurarse automáticamente a los 30 días. |

#### e. Criterios de Aceptación (Formato Gherkin: Dado / Cuando / Entonces)

| Historia | Escenario | Criterio de Aceptación |
|---|---|---|
| **HDU-01** | Identificación automática por usuario de la App de INACAP | **Dado** que un estudiante inicia sesión con su usuario institucional de la App de INACAP perteneciente a Sede Maipú, **Cuando** ingresa a la sección Alerta Sede, **Entonces** el sistema reconoce automáticamente su perfil y su sede sin pedirle digitar nuevamente su RUT, mostrándole las alertas de Sede Maipú. |
| **HDU-02** | Superación de umbral climático en Maipú | **Dado** que el umbral de alerta roja por lluvia en 24h está configurado en 40 mm, **Cuando** la consulta meteorológica de Sede Maipú registra una proyección de 45 mm, **Entonces** el sistema clasifica el riesgo en **Rojo** y genera una recomendación pendiente para el Administrador de Sede. |
| **HDU-03 / HDU-04** | Aprobación directiva y recepción en la App | **Dado** que existe una recomendación pendiente en el panel directivo, **Cuando** el Administrador de Sede pulsa *"Aprobar y Enviar"*, **Entonces** el aviso se publica de inmediato en la bandeja del simulador de la App de INACAP de los estudiantes y docentes de Sede Maipú. |
| **HDU-05** | Subida de foto de calle anegada | **Dado** que un alumno detecta inundación en el paradero de Av. Pajaritos frente a la sede, **Cuando** adjunta una foto y comentario breve desde la App, **Entonces** el sistema comprime la imagen y publica el reporte con fecha y hora. |

#### f. Prototipado y Mockups Móviles del Flujo de Escalamiento Institucional (Doble Botón de Aprobación)

Para tangibilizar la interacción de los diferentes perfiles y enriquecer la especificación técnica de las Historias de Usuario (alineado a la hoja `2.Mockup` de la planilla oficial `HDU_Inacap.xlsx`), se diseñaron los prototipos móviles fotorrealistas individuales (un teléfono por vista) que reflejan el **Flujo de Escalamiento Completo de Crisis**.

Bajo este flujo, la activación de una emergencia climática en INACAP Sede Maipú exige el cumplimiento estricto del **Principio de Doble Control (*Four-Eyes Principle*)**, donde tanto el Administrador de Sede como el Vicerrector deben presionar sus respectivos botones para despachar la alerta a la comunidad:

```
[ Monitoreo Climático Hiperlocal ]
                │
                ▼
  1.° BOTÓN (Admin de Sede): Toma la Determinación Operativa y Eleva a Vicerrectoría
                │
                ▼
  2.° BOTÓN (Vicerrector de Sede): Autoriza Institucionalmente y Despacha con FaceID
                │
                ▼
  [ Notificación Push Inmediata (<2s) a 4.120 Alumnos y Docentes en la App de INACAP ]
```

---

##### 1. Vista Móvil Administrador de Sede: Toma de Determinación Operativa (1.° Botón)

![Vista Administrador de Sede - Determinación](img/phone1_admin.png)

*Figura 1: Pantalla móvil del Administrador de Operaciones de Sede Maipú. Detecta la superación de umbrales críticos (46.5 mm), toma la determinación operativa de suspender clases presenciales y presiona el 1.° Botón obligatorio para elevar la solicitud a Vicerrectoría.*

* **Toma de Determinación:** El Administrador de Sede evalúa las condiciones del perímetro y formula la propuesta de suspensión preventiva.
* **1.° Botón Obligatorio:** `[⚡ 1.° BOTÓN: DETERMINAR Y ELEVAR A VICERRECTORÍA]`. La alerta no se publica a los estudiantes de inmediato; queda en estado *"Pendiente de Visación"*.

---

##### 2. Vista Móvil Vicerrector de Sede: Autorización y Despacho Final (2.° Botón)

![Vista Vicerrector de Sede - Autorización](img/phone2_vicerrector.png)

*Figura 2: Pantalla móvil del Vicerrector de Sede Maipú en «Modo Dirección». Recibe la solicitud elevada por Operaciones, revisa el impacto en los 4.120 alumnos y 182 docentes, y ejecuta el 2.° Botón con validación biométrica FaceID para despachar la alerta oficial a toda la comunidad.*

* **Autoridad Formal:** El Vicerrector visa institucionalmente la medida con trazabilidad jurídica bajo la Ley N° 21.663.
* **2.° Botón Obligatorio:** `[🛡️ 2.° BOTÓN: AUTORIZAR SUSPENSIÓN Y DESPACHAR A TODA LA SEDE]`. Solo al presionar este botón se gatilla la difusión masiva en la nube.

---

##### 3. Vista Móvil Estudiantes y Docentes: Recepción de Alerta Oficial Certificada

![Vista Estudiantes y Docentes - Recepción Alerta](img/phone3_student.png)

*Figura 3: Pantalla móvil del Estudiante y Docente en la App de INACAP. Recibe instantáneamente la alerta roja con certificación de doble firma (Determinado por Admin de Sede y Autorizado por Vicerrectoría), eliminando la incertidumbre de traslados.*

* **Identificación Automática:** Reconoce la sesión institucional del alumno (`Alexis Ferrada Pérez · Ing. Informática · RUT: 20.330.210-4 · Sede Maipú`).
* **Certeza Oficial:** Muestra el sello de escalamiento completado y el paso inmediato a clases virtuales sincrónicas en Microsoft Teams.
* **Reporte Colaborativo (HDU-05):** Permite subir fotos de paraderos y calles anegadas en Av. Pajaritos para apoyar el monitoreo.

---

##### 1. Ecosistema Móvil Integrado: Autorización y Recepción en 1 Clic (Perspectiva 3D)

![Ecosistema Móvil Integrado - Vicerrector y Alumno](img/mockup_3d_duo_vicerrector_alumno.png)

*Figura 1: Representación 3D del flujo integrado en la App de INACAP. A la izquierda, el Vicerrector de Sede autoriza la suspensión en su smartphone con un toque. Al centro, el motor Cloud distribuye la notificación push en menos de 2 segundos. A la derecha, el estudiante recibe de forma inmediata la alerta oficial en su teléfono móvil.*

---

##### 2. Vista Detallada Mobile: App del Vicerrector de Sede en «Modo Dirección»

![App INACAP - Modo Dirección para Vicerrector](img/mockup_3d_vista_vicerrector_app.png)

*Figura 2: Interfaz móvil de la App de INACAP para el Vicerrector de Sede Maipú. Despliega la tarjeta de emergencia climática con el pronóstico de 46.5 mm en Av. Pajaritos, el conteo de comunidad afectada (4.120 alumnos matriculados en la jornada) y el botón de visación directiva en 1 toque con supervisión humana obligatoria (Human-in-the-Loop).*

* **Identificación del Rol Directivo:** Encabezado con perfil institucional (`Dr. Roberto Muñoz Valenzuela · Vicerrector INACAP Sede Maipú`), asignando trazabilidad jurídica bajo la Ley N° 21.663.
* **Tarjeta de Crisis Perimetral:** Resumen ejecutivo redactado de forma asistida a partir de la API Open-Meteo y los reportes de terreno.
* **Visación Inmediata con FaceID:** Botón de acción directiva `[✓ VISAR Y DECRETAR CLASES ONLINE]`, con alternativas de solicitar mayores antecedentes o mantener la presencialidad.
* **Navegación Especializada:** Barra inferior con accesos a *Inicio*, *Crisis Sede* (con indicador de alerta activa), *Métricas* y *Perfil*.

---

##### 3. Vista Detallada Mobile: App del Estudiante y Docente (HDU-01 & HDU-04)

![App INACAP - Vista Estudiante y Docente](img/mockup_3d_vista_estudiante_app.png)

*Figura 3: Interfaz móvil de la App de INACAP para Estudiantes y Docentes. Reconocimiento automático de pertenencia a Sede Maipú, tarjeta de alerta roja destacada con firma digital de Vicerrectoría y botón para reportar con foto.*

* **Identificación Transparente:** La sesión ya asocia el perfil (`Alexis Ferrada Pérez · Ing. Informática · RUT: 20.330.210-4 · Sede Maipú`), entregando certidumbre inmediata.
* **Certeza Institucional Oficial:** Mensaje claro con sello oficial: *"Suspensión Presencial: Clases Online por inundación en paraderos de Av. Pajaritos. Conéctate a Teams (Visado por: Vicerrectoría Sede Maipú)"*, erradicando rumores en redes sociales.
* **Reporte Colaborativo Comunitario (HDU-05):** Botón directo para que los alumnos que ya van en camino capturen fotografías de calles anegadas y las compartan con el centro de operaciones.

---

### 4. Determinación de las metodologías y necesidades de seguridad

#### a. Comparación de Metodologías

| Dimensión | **Kanban (Seleccionada)** | **Scrum** | **Cascada (Waterfall)** |
|---|---|---|---|
| **Flujo de Trabajo** | Continuo a través de un tablero visual con 5 columnas (`Por hacer`, `En análisis`, `En desarrollo`, `En prueba`, `Terminado`). | Iteraciones cerradas (*Sprints* de 2 a 4 semanas) con eventos fijos. | Secuencial y rígido; no avanza a la siguiente fase hasta cerrar la anterior. |
| **Idoneidad para Plan de 9 Semanas** | **Alta:** Permite controlar semana a semana el avance de las 9 semanas y validar cada tarjeta con el docente. | **Media:** Exige roles separados (*Product Owner*, *Scrum Master*, *Developers*) que resultan sobrecargados en equipos pequeños. | **Baja:** Poca capacidad de respuesta ante ajustes solicitados por el profesor en clases. |
| **Punto de Revisión Docente** | Columna dedicada **`En prueba`** donde cada entregable espera el visto bueno del docente antes de pasar a `Terminado`. | Solo al final del Sprint (*Sprint Review*). | Solo al término del semestre. |

#### b. Selección y Justificación de la Metodología + Enfoque de Ingeniería Aumentada

1. **Gestión Visual de Flujo Continuo con Kanban en GitHub:**  
   Se selecciona **Kanban** apoyado en **GitHub Projects & Issues** (`Alerta Sede – Kanban`) porque permite gestionar de forma visual y transparente las **9 semanas del proyecto** desde cero: cada actividad del diagnóstico y cada futura funcionalidad del software es una tarjeta con su propio checklist, bitácora de comentarios y estado visible (`Por hacer`, `En análisis`, `En desarrollo`, `En prueba`, `Terminado`).

2. **Marco Metodológico de Ingeniería de Software Aumentada (AI-Augmented Engineering):**  
   Para optimizar los tiempos de ciclo y asegurar la entrega oportuna de los hitos académicos en 9 semanas, el proyecto adopta la **Ingeniería de Software Aumentada**. Este paradigma metodológico incorpora:
   * **Aceleración Cognitiva y Andamiaje de Código (Scaffolding):** Asistencia algorítmica para la definición de esquemas de base de datos relacional y contratos de interfaz, eliminando el código repetitivo (*boilerplate*).
   * **Generación Asistida de Casos de Prueba (QA):** Modelamiento asistido de escenarios límite (*edge cases*) de tormenta y anegamiento vial para verificar la resiliencia del software antes de su puesta en marcha.
   * **Síntesis Estructurada de Documentación:** Automatización de especificaciones técnicas alineadas a los formatos oficiales de INACAP (IEEE 830 y Guía ABPro).

3. **Definición Tecnológica para las Siguientes Etapas (según Guía ABPro U1):**
   * **Lenguaje de Programación:** TypeScript / JavaScript para la lógica de negocio y HTML5 / CSS3 para la interfaz web progresiva (PWA) que simulará la App de INACAP.
   * **Tipo de Base de Datos:** Base de datos relacional **SQL** (SQLite / Cloudflare D1) para almacenar de forma estructurada los usuarios simulados de la sede, umbrales, evaluaciones climáticas, recomendaciones, avisos, reportes e historial de auditoría.
   * **Tipo de Almacenamiento e Infraestructura:** Computación en la nube (*Serverless Edge* en Cloudflare Free Tier), optimizando el presupuesto de licencias y asegurando alta disponibilidad durante emergencias climáticas.

#### c. Seguridad TI, Gobernanza Algorítmica y Razonamiento Ético Profesional

De acuerdo con los lineamientos de la Guía ABPro Unidad 1 (ISO/IEC 27001, **Ley Marco de Ciberseguridad N° 21.663**, **Decreto Supremo N° 7** y **Ley N° 19.628**), se establecen las siguientes medidas de seguridad y principios éticos desde el diseño:

1. **Confidencialidad y Protección del Perfil Estudiantil (RUT y Sede):**  
   El sistema aprovecha la sesión institucional de INACAP únicamente para conocer la sede del alumno y entregarle la alerta correspondiente. El RUT y los datos personales nunca se muestran a otros usuarios ni se emplean con fines ajenos a la prevención climática.
2. **Integridad y Control de Acceso por Roles (RBAC):**  
   Solo el rol **Administrador de Sede** puede aprobar y difundir una alerta oficial hacia la App de INACAP, y solo el rol **Administrador TI** puede modificar los umbrales meteorológicos, evitando alteraciones no autorizadas o falsas alarmas.
3. **Disponibilidad y Trazabilidad (Logs de Auditoría):**  
   Cada aprobación, edición o descarte de una alerta queda registrada en una tabla de auditoría con marca de tiempo y responsable, cumpliendo con las exigencias de trazabilidad del Decreto N° 7.
4. **Razonamiento Ético y Ciudadanía:**  
   El software mantiene siempre la supervisión humana (*Human-in-the-Loop*) del Administrador de Sede antes de suspender actividades, resguardando la seguridad física de los estudiantes y docentes en sus traslados hacia Maipú con responsabilidad social y transparencia.

---

## CONCLUSIONES Y RECOMENDACIONES

1. **Diagnóstico desde la Causa Raíz:** Aplicar la Técnica de los 5 Porqués permitió identificar que la problemática en INACAP Sede Maipú radica en la falta de conexión entre el pronóstico climático del perímetro de la sede y un canal de aviso temprano en la App de INACAP.
2. **Contabilización de Horas-Hombre y Eficiencia por Ingeniería Aumentada:** El análisis de esfuerzo cuantifica formalmente **108 Horas-Hombre (HH)** netas estructuradas en 9 semanas (12 HH/semana), valorizadas en **$1.728.000 CLP**. La incorporación de metodologías de **Ingeniería de Software Aumentada** demuestra una reducción del **35,7% del esfuerzo técnico** respecto a la línea base tradicional (168 HH), ahorrando **60 HH** y **$960.000 CLP** en desarrollo, consolidando un costo real total de **$1.890.000 CLP** y un presupuesto de **$2.079.000 CLP** con 10% de reserva de contingencia.
3. **Integración Natural con el Usuario de INACAP y Gestión Kanban:** Utilizar la propia sesión del usuario de la App de INACAP (que ya identifica su RUT y pertenencia a Sede Maipú) y gestionar las **9 semanas** mediante el tablero **Kanban en GitHub** deja una base sólida y trazable para pasar al diseño y construcción en la Unidad 2.

---

## REFERENCIAS BIBLIOGRÁFICAS

* Anderson, D. J. (2010). *Kanban: Successful Evolutionary Change for Your Technology Business*. Blue Hole Press.
* Biblioteca del Congreso Nacional de Chile [BCN]. (2024). *Ley N° 21.663: Ley Marco de Ciberseguridad*. https://www.bcn.cl/leychile/navegar?i=1202434
* Biblioteca del Congreso Nacional de Chile [BCN]. (2023). *Decreto Supremo N° 7: Establece Norma Técnica de Seguridad de la Información y Ciberseguridad*. https://www.bcn.cl/leychile/navegar?idNorma=1192704
* INACAP. (2026). *Guía ABPro Unidad 1: Diagnóstico del Problema Informático (Código: TIHV43)*. Área Académica Tecnologías de Información y Ciberseguridad.
* ISO/IEC. (2022). *ISO/IEC 27001:2022 Information security, cybersecurity and privacy protection — Information security management systems*.
* Project Management Institute [PMI]. (2021). *Guía de los Fundamentos para la Dirección de Proyectos (Guía del PMBOK)* (7.ª ed.). PMI.
* Sommerville, I. (2016). *Ingeniería de Software* (10.ª ed.). Pearson Educación.
