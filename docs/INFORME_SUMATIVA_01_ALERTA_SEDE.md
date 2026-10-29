# INFORME TÉCNICO · EVALUACIÓN SUMATIVA 01
## Diagnóstico del Problema Informático y Especificación de Requerimientos

**Proyecto:** Alerta Sede · Sistema de Alerta Temprana y Gestión de Riesgo Climático  
**Institución:** INACAP Sede Maipú  
**Área Académica:** Tecnologías de Información y Ciberseguridad  
**Carrera:** Ingeniería en Informática / Analista Programador  
**Asignatura:** Proyecto Integrado (Código: TIHV43)  
**Sección:** TIHV43  
**Docente:** Manuel Esteban Rojas Villarroel  
**Estudiante:** Alexis Ferrada Pérez  
**Fecha de Entrega:** 5 de noviembre de 2026  

---

## ÍNDICE DE CONTENIDOS

1. [RESUMEN EJECUTIVO](#resumen-ejecutivo)
2. [DESARROLLO](#desarrollo)
   - [1. Identificación de Antecedentes](#1-identificación-de-antecedentes)
     - [a. Objetivo del Proyecto](#a-objetivo-del-proyecto)
     - [b. Alcance](#b-alcance)
     - [c. Stakeholders](#c-stakeholders)
     - [d. Supuestos y Restricciones](#d-supuestos-y-restricciones)
     - [e. Hitos Principales](#e-hitos-principales)
   - [2. Planificación del Levantamiento de Datos e Información de Interés](#2-planificación-del-levantamiento-de-datos-e-información-de-interés)
     - [a. Cronograma General](#a-cronograma-general)
   - [3. Especificación de las Necesidades](#3-especificación-de-las-necesidades)
     - [a. Descripción General](#a-descripción-general)
     - [b. Historias de Usuario](#b-historias-de-usuario)
     - [c. Requerimientos Funcionales](#c-requerimientos-funcionales)
     - [d. Requerimientos No Funcionales](#d-requerimientos-no-funcionales)
     - [e. Criterios de Aceptación](#e-criterios-de-aceptación)
   - [4. Determinación de Metodologías y Necesidades de Seguridad](#4-determinación-de-metodologías-y-necesidades-de-seguridad)
     - [a. Comparación de Metodologías](#a-comparación-de-metodologías)
     - [b. Selección y Justificación de la Metodología](#b-selección-y-justificación-de-la-metodología)
     - [c. Seguridad y Razonamiento Ético](#c-seguridad-y-razonamiento-ético)
3. [CONCLUSIONES](#conclusiones)
4. [REFERENCIAS BIBLIOGRÁFICAS](#referencias-bibliográficas)
5. [ANEXOS](#anexos)

---

## RESUMEN EJECUTIVO

El presente informe técnico constituye la entrega formal de la **Evaluación Sumativa 01** de la asignatura **Proyecto Integrado (TIHV43)**. En él se desarrolla la etapa de diagnóstico informático, especificación de requerimientos, determinación metodológica y diseño de seguridad para el proyecto **"Alerta Sede"**, una plataforma orientada a resolver la falta de anticipación y comunicación oportuna ante emergencias meteorológicas severas que afectan a la comunidad educativa de **INACAP Sede Maipú**.

Históricamente, los eventos climáticos intensos (precipitaciones concentradas, inundaciones en los nudos viales de Av. Américo Vespucio y ráfagas de viento) provocan anegamientos en los accesos y cortes en el transporte público, desencadenando decisiones reactivas de suspensión o virtualización de clases adoptadas con escasa antelación. Esta situación expone la integridad física de miles de estudiantes y docentes a traslados peligrosos, desinformación y pérdidas de horas pedagógicas.

Para mitigar esta problemática, **Alerta Sede** plantea una solución tecnológica integral basada en computación distribuida de borde (*Edge Computing*), que integra:
1. Ingesta automatizada y horaria de datos meteorológicos hiperlocales desde Open-Meteo.
2. Un motor determinista de evaluación de riesgo calibrado con umbrales territoriales de Maipú.
3. Un mecanismo asistido que genera recomendaciones accionables directas para el **Administrador de Sede**, quien puede aprobar la transición a clases online o emitir avisos preventivos en solo dos clics.
4. Un canal desacoplado mediante patrón Adaptador capaz de notificar a la comunidad vía Progressive Web App (PWA) y preparado para enlazarse a la App oficial de INACAP.
5. Un módulo de verificación ciudadana con captura fotográfica georreferenciada.

El proyecto se planifica bajo un marco de trabajo ágil iterativo derivado de **Scrum**, contemplando principios de privacidad por diseño (*Privacy by Design*), alta disponibilidad (*Serverless Edge*) y un riguroso compromiso ético con la seguridad de las personas.

---

## DESARROLLO

### 1. Identificación de Antecedentes

#### a. Objetivo del Proyecto

##### Objetivo General
Desarrollar e implementar un sistema de software integral para la detección temprana de riesgos climáticos y la difusión oportuna de alertas institucionales en INACAP Sede Maipú, que permita a las autoridades de sede tomar decisiones operativas fundadas y notificar eficazmente a la comunidad antes de que se produzcan situaciones de peligro en los desplazamientos.

##### Objetivos Específicos
1. **Automatizar el monitoreo meteorológico:** Integrar servicios meteorológicos hiperlocales para consultar periódicamente precipitación acumulada en 24 horas, intensidad horaria y velocidad de ráfagas de viento en las coordenadas exactas de Sede Maipú (-33.5118, -70.7523).
2. **Implementar un motor de evaluación de riesgo:** Clasificar automáticamente el nivel de amenaza (Verde, Amarillo o Rojo) mediante reglas de decisión contrastadas contra umbrales parametrizables por la administración técnica.
3. **Optimizar el flujo de toma de decisiones directivas:** Proveer un panel de control con recomendaciones preconfiguradas que permita al Administrador de Sede validar, editar o descartar acciones institucionales (como el paso a clases virtuales) en menos de un minuto.
4. **Habilitar canales de alerta multirrol accesibles:** Distribuir las notificaciones hacia estudiantes y docentes mediante una interfaz web progresiva (PWA) de bajo consumo de datos y diseñar el adaptador de conexión hacia la API de notificaciones de la App oficial de INACAP.
5. **Incorporar validación colaborativa de terreno:** Permitir a docentes y alumnos reportar condiciones críticas del entorno (anegamientos, caídas de árboles) mediante reportes con evidencia fotográfica y marcas temporales auditadas.

---

#### b. Alcance

##### Elementos Incluidos (En Alcance)
* **Ingesta horaria de pronósticos:** Consumo continuo de API meteorológica pública (Open-Meteo) mediante tareas programadas automáticas (*Cron Triggers*).
* **Motor de reglas de riesgo:** Algoritmo que calcula el nivel de riesgo y genera la recomendación operativa correspondiente.
* **Módulo de gestión de umbrales:** Interfaz exclusiva para el Administrador TI para ajustar valores críticos (lluvia en 24h, lluvia por hora, ráfagas de viento).
* **Consola de decisión directiva:** Interfaz protegida para el Administrador de Sede con aprobación en dos clics y registro obligatorio del motivo en caso de descarte.
* **Bandeja de avisos institucional:** Despliegue de alertas activas para perfiles de estudiantes y docentes en la PWA con soporte offline y microanimaciones de estado.
* **Módulo de reportes comunitarios:** Captura de fotografías con compresión automática en el cliente y purga programada a los 30 días.
* **Simulador de emergencias:** Generador de escenarios críticos (tormentas extremas, lluvias intensas) para ensayos y auditoría de tiempos de respuesta sin esperar un evento real.
* **Arquitectura de microservicios en el Edge:** Despliegue sobre Cloudflare Workers, almacenamiento transaccional en Cloudflare D1 (SQLite distribuido) y PWA estática.

##### Elementos Fuera del Alcance (Exclusiones)
* **Envío masivo de SMS o telefonía:** La plataforma no costeará planes de mensajería celular directa, canalizándose exclusivamente por Internet móvil y PWA.
* **Control de acceso biométrico o asistencia presencial:** El sistema no registra asistencia en aula, limitándose a comunicar el cambio de modalidad pedagógica.
* **Mantenimiento de infraestructura física comunal:** No gestiona desvíos de tránsito ni obras municipales en canalizaciones de Maipú.
* **Integración nativa definitiva en los servidores centrales de INACAP:** En esta etapa se implementa el adaptador de software (*Simulator Pattern* / *Adapter Pattern*), quedando la conexión productiva sujeta a la entrega de credenciales y autorización por parte de la Dirección de Tecnologías de INACAP.

---

#### c. Stakeholders

| Rol / Categoría | Nombre / Entidad | Responsabilidad y Nivel de Interés |
| :--- | :--- | :--- |
| **Sponsor / Cliente Directo** | Vicerrectoría y Administración de Sede Maipú | Máxima autoridad decisional. Autoriza suspensiones o paso a clases online. Alto interés en proteger a la comunidad y salvaguardar la continuidad operativa. |
| **Administración Técnica TI** | Dirección de Tecnologías / Soporte TI Sede | Configuración de umbrales meteorológicos, monitoreo de disponibilidad del servicio e integración de APIs. |
| **Product Owner (Scrum)** | Alexis Ferrada Pérez | Definición, priorización del Product Backlog y aseguramiento del valor funcional entregado a la sede. |
| **Scrum Master & Dev Team** | Alexis Ferrada Pérez | Planificación de sprints, arquitectura técnica, desarrollo de software, testing y despliegue continuo. |
| **Usuarios Finales: Estudiantes** | Comunidad estudiantil INACAP Maipú | Recepción oportuna de avisos preventivos en sus dispositivos; envío de reportes visuales de anegamiento. |
| **Usuarios Finales: Docentes** | Cuerpo académico de la sede | Recepción de avisos para ajustar su planificación didáctica a entornos virtuales oportunamente. |

---

#### d. Supuestos y Restricciones

##### Supuestos
* La API pública de Open-Meteo mantendrá una disponibilidad operativa mínima de 99.5% sin requerir contratos de pago para volúmenes de consulta horarios.
* Los estudiantes y docentes de la sede cuentan con dispositivos inteligentes con acceso a conectividad móvil (3G/4G/5G o Wi-Fi institucional).
* La administración de Sede Maipú cuenta con personal directivo de turno disponible para validar o rechazar alertas preventivas generadas en horario hábil y temprano en la mañana (06:30 a 07:30 hrs).
* La plataforma Cloudflare mantendrá el nivel gratuito de Cloudflare Workers y D1 con holgura suficiente para el tráfico estimado del piloto (hasta 100.000 solicitudes diarias gratuitas).

##### Restricciones
* **Presupuesto Cero para Infraestructura:** Todo el desarrollo debe sustentarse en tecnologías Cloud de nivel gratuito (*Free Tier*) sin costos operativos recurrentes para el estudiante.
* **Tiempo Límite Académico:** El desarrollo, pruebas y documentación deben concluir dentro del calendario semestral 2026, con hitos estrictos fijados en el Ambiente de Aprendizaje.
* **Segregación de Roles:** Ningún estudiante o docente puede emitir una alerta general; la facultad de alertar masivamente queda restringida al Administrador de Sede.
* **Almacenamiento Acotado de Medios:** La base de datos D1 no debe sobrecargarse con imágenes de alta resolución, imponiendo compresión obligatoria en el navegador antes de la transmisión.

---

#### e. Hitos Principales

| Hito | Descripción | Fecha Estimada | Estado |
| :--- | :--- | :--- | :--- |
| **H1: Incepción y Diagnóstico** | Levantamiento de necesidades, definición de requerimientos y entrega de Evaluación Sumativa 01. | 05 de Noviembre 2026 | **En curso / Finalizando** |
| **H2: Sprint 1 - Core & Motor de Riesgo** | Modelo de datos D1, ingesta de Open-Meteo, cálculo de riesgo y simulador de escenarios. | 16 de Noviembre 2026 | **Completado (Prototipo)** |
| **H3: Sprint 2 - PWA y Consola Directiva** | Interfaz de aprobación en 2 clics para el Administrador y bandeja de avisos para estudiantes. | 27 de Noviembre 2026 | **Completado (Prototipo)** |
| **H4: Sprint 3 - Reportes Ciudadanos y Cloud** | Subida de reportes con fotos, depuración periódica y despliegue en Cloudflare Workers. | 08 de Diciembre 2026 | **Completado (Prototipo)** |
| **H5: Cierre y Defensa del Proyecto** | Pruebas de integración final, informe de cierre y defensa presencial de la solución. | Diciembre 2026 | **Programado** |

---

### 2. Planificación del Levantamiento de Datos e Información de Interés

#### a. Cronograma General

El proyecto adopta un ciclo de desarrollo ágil estructurado en **Sprints de 2 semanas de duración**, garantizando entregas de software funcionales y testeables de manera incremental.

##### Tabla del Cronograma General

| Tarea / Fase | Fecha Inicio | Fecha Fin | Duración | Dependencias | Entregable Clave |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Fase 1: Diagnóstico y Definición** | 22/10/2026 | 05/11/2026 | 14 días | Ninguna | Documento de Diagnóstico y Requerimientos (Sumativa 01) |
| **Fase 2: Levantamiento Técnico de Datos** | 25/10/2026 | 31/10/2026 | 7 días | Diagnóstico | Estudio de APIs meteorológicas y umbrales de lluvia comunales |
| **Sprint 1: Motor de Riesgo y API Edge** | 01/11/2026 | 14/11/2026 | 14 días | Levantamiento | Endpoints REST, Cron Trigger y algoritmo evaluador de umbrales |
| **Sprint 2: Front-End PWA y Consola de Decisión** | 15/11/2026 | 28/11/2026 | 14 días | Sprint 1 | PWA responsiva, autenticación por roles y flujo de aprobación en 2 clics |
| **Sprint 3: Reportes en Terreno y Adaptadores** | 29/11/2026 | 09/12/2026 | 11 días | Sprint 2 | Módulo de fotografía comprimida, purga a 30 días y patrón Adaptador |
| **Fase 4: Pruebas de Estrés y Simulacros** | 10/12/2026 | 15/12/2026 | 6 días | Sprint 3 | Validación de simulacro de tormenta y auditoría de rendimiento |
| **Fase 5: Cierre y Entrega Final** | 16/12/2026 | 22/12/2026 | 7 días | Fase 4 | Informe Final, Memoria de Arquitectura y Defensa de Título |

---

### 3. Especificación de las Necesidades

#### a. Descripción General
La solución tecnológica **Alerta Sede** consiste en un ecosistema desacoplado que opera en el borde de la red (*Cloudflare Edge Network*), compuesto por un Worker en TypeScript, una base de datos relacional distribuida (*Cloudflare D1*) y una Progressive Web App (PWA) construida con estándares web modernos (HTML5 semántico, CSS responsivo con variables de diseño y JavaScript modular nativo sin sobrecarga de frameworks pesados).

El sistema monitoriza pasivamente las variables climáticas de Maipú. Al detectarse precipitaciones que superen los 10 mm en 24h, 4 mm/h o ráfagas mayores a 50 km/h, se genera una alerta amarilla; al superar 25 mm en 24h, 8 mm/h o 70 km/h, la alerta escala a roja. La plataforma genera automáticamente una recomendación institucional (*"clases online"* o *"aviso preventivo"*), notificando al Administrador de Sede para que este autorice la publicación masiva.

---

#### b. Historias de Usuario

A continuación se formalizan las Historias de Usuario principales, siguiendo la plantilla estándar de la industria y la rúbrica del ramo:

##### HDU-01: Evaluación Automática de Riesgo Climático
* **Como:** Administrador de Sede.
* **Quiero:** Que el sistema consulte el pronóstico meteorológico cada hora y evalúe los umbrales de precipitación y viento automáticamente.
* **Para:** Anticiparme a frentes de mal tiempo sin tener que revisar manualmente múltiples aplicaciones o sitios web externos.
* **Criterios de Aceptación:**
  1. El cron job debe ejecutarse puntualmente al inicio de cada hora.
  2. Si la lluvia proyectada supera el umbral amarillo o rojo, se debe registrar una evaluación y generar una recomendación en estado `pendiente`.
  3. Si las condiciones son normales, el sistema debe registrar la evaluación en nivel `verde` sin requerir intervención humana.

##### HDU-02: Aprobación Ejecutiva en Dos Clics
* **Como:** Administrador de Sede.
* **Quiero:** Recibir una propuesta de acción institucional clara y poder aprobarla con un máximo de dos clics desde mi teléfono móvil.
* **Para:** Difundir la decisión de pasar a clases virtuales antes de las 07:00 AM con la máxima rapidez y agilidad.
* **Criterios de Aceptación:**
  1. La interfaz directiva debe mostrar el motivo meteorológico resumido y el texto sugerido del aviso.
  2. Al pulsar "Aprobar y Emitir Aviso", el estado debe cambiar a `aprobada` y publicarse inmediatamente en la bandeja institucional.
  3. Si la autoridad decide no emitir el aviso, debe seleccionar "Descartar" e ingresar obligatoriamente un motivo para fines de auditoría.

##### HDU-03: Visualización Inmediata de Avisos para Estudiantes
* **Como:** Estudiante de INACAP Sede Maipú.
* **Quiero:** Visualizar de inmediato el estado de la sede y las alertas vigentes al ingresar a la app.
* **Para:** Evitar salir de mi hogar en trayectos peligrosos si las clases presenciales han sido suspendidas o virtualizadas.
* **Criterios de Aceptación:**
  1. La pantalla principal debe exhibir un indicador visual de color (Verde, Amarillo o Rojo) con tipografía legible.
  2. La PWA debe actualizar la bandeja de avisos en segundo plano cada 20 segundos sin necesidad de recargar la página completa.
  3. Los avisos deben detallar la acción específica (ej. "Clases pasan a modalidad online").

##### HDU-04: Reporte Comunitario con Evidencia Fotográfica
* **Como:** Estudiante o Docente en tránsito.
* **Quiero:** Enviar un reporte con foto y breve descripción si presencio inundaciones o bloqueos en los accesos a la sede.
* **Para:** Alertar a las autoridades de situaciones imprevistas en el terreno que los radares meteorológicos satelitales no alcanzan a detectar.
* **Criterios de Aceptación:**
  1. El usuario debe poder tomar una fotografía directamente con la cámara del dispositivo móvil.
  2. La imagen debe comprimirse en el cliente a resolución estándar antes de transmitirse para ahorrar datos móviles.
  3. El reporte debe quedar asociado al ID del usuario y a la marca temporal exacta de captura.

##### HDU-05: Configuración de Umbrales Territoriales
* **Como:** Administrador de TI.
* **Quiero:** Ajustar los valores numéricos de alerta amarilla y roja para lluvia acumulada, lluvia horaria y viento.
* **Para:** Calibrar la sensibilidad del sistema de acuerdo con la capacidad real de absorción y drenaje observada en Sede Maipú.
* **Criterios de Aceptación:**
  1. Solo usuarios con rol `admin_ti` tienen acceso a la vista de configuración de umbrales.
  2. Toda modificación debe validar que el umbral amarillo sea estrictamente menor al umbral rojo.
  3. Cada cambio debe registrarse en la tabla de auditoría indicando fecha y usuario responsable.

---

#### c. Requerimientos Funcionales

| Código | Nombre del Requerimiento | Descripción Detallada | Prioridad (MoSCoW) |
| :--- | :--- | :--- | :--- |
| **RF01** | Ingesta Meteorológica Programada | El sistema debe conectarse cada 60 minutos a la API de Open-Meteo para obtener datos de lluvia horaria, acumulada y viento en las coordenadas de la sede. | Must Have |
| **RF02** | Motor de Cálculo de Riesgo | El sistema debe comparar los datos climáticos contra la tabla de umbrales y clasificar el estado en Verde, Amarillo o Rojo. | Must Have |
| **RF03** | Generación de Recomendación | Al detectarse nivel Amarillo o Rojo, el sistema debe redactar una recomendación y mensaje institucional automático en estado `pendiente`. | Must Have |
| **RF04** | Aprobación Directiva en Dos Clics | El Administrador de Sede debe poder aprobar una recomendación con dos acciones en pantalla, despachándola a los canales de salida. | Must Have |
| **RF05** | Descarte Justificado de Recomendación | El Administrador de Sede debe poder descartar una recomendación registrando un motivo en texto obligatorio. | Should Have |
| **RF06** | Bandeja de Avisos en PWA | La aplicación debe desplegar a los usuarios autenticados los avisos institucionales activos con fecha, nivel de riesgo y cuerpo del mensaje. | Must Have |
| **RF07** | Envío de Reportes con Fotografía | Los usuarios de la comunidad deben poder capturar y enviar reportes de terreno acompañados de fotografía y descripción. | Should Have |
| **RF08** | Autenticación Basada en Roles | El sistema debe verificar la identidad del usuario y otorgar permisos segregados según rol (`admin_sede`, `admin_ti`, `comunidad`). | Must Have |
| **RF09** | Simulación de Escenarios Climáticos | El sistema debe permitir al Administrador simular escenarios sintéticos (tormenta severa, temporal) para validar flujos y tiempos de respuesta. | Could Have |
| **RF10** | Trazabilidad y Auditoría de Acciones | Cada cambio de umbral, aprobación de aviso o descarte debe persistirse en una bitácora histórica inmutable con timestamp. | Must Have |

---

#### d. Requerimientos No Funcionales

| Código | Atributo de Calidad | Especificación Métrica Verificable |
| :--- | :--- | :--- |
| **RNF01** | **Rendimiento y Latencia** | El tiempo de respuesta de los endpoints de consulta de estado y avisos no debe superar los **250 milisegundos** bajo condiciones normales, aprovechando la red global distribuida de Cloudflare Edge. |
| **RNF02** | **Disponibilidad** | La plataforma debe garantizar una disponibilidad del servicio mínima del **99.9%**, operando sobre una infraestructura Serverless sin punto único de falla (*Single Point of Failure*). |
| **RNF03** | **Seguridad en Tránsito** | Todas las comunicaciones entre clientes y servidores deben ejecutarse obligatoriamente bajo cifrado **HTTPS con TLS 1.3**; las sesiones deben gestionarse mediante tokens criptográficos aleatorios de 32 bytes con expiración. |
| **RNF04** | **Eficiencia y Consumo de Datos** | Las imágenes capturadas para reportes ciudadanos deben comprimirse en el cliente en formato WebP o JPEG a un peso inferior a **150 KB**, asegurando bajo consumo de la cuota de datos móviles del estudiante. |
| **RNF05** | **Usabilidad y Accesibilidad** | La interfaz debe ser completamente adaptable (*Responsive Design*) para resoluciones desde 320px de ancho (móviles estándar), cumpliendo con estándares de contraste WCAG 2.1 nivel AA y soportando instalación PWA en iOS y Android. |
| **RNF06** | **Mantenibilidad y Acoplamiento** | El subsistema de notificación debe implementar el patrón de diseño de software **Adaptador (Adapter Pattern)**, de modo que el cambio del simulador hacia la API oficial de INACAP se efectúe modificando únicamente una variable de entorno en `wrangler.toml`. |

---

#### e. Criterios de Aceptación

Para garantizar el cumplimiento de los requerimientos funcionales, se definen los siguientes criterios de aceptación estructurados bajo la metodología *Behavior-Driven Development* (Dado / Cuando / Entonces):

* **Criterio RF02 / RF03 (Detección y Recomendación de Riesgo):**
  * *Dado* que la tarea programada consulta a Open-Meteo y detecta una lluvia proyectada de 32 mm en 24 horas (umbral rojo > 25 mm).
  * *Cuando* el motor de riesgo procesa la evaluación.
  * *Entonces* el sistema debe asignar el nivel `rojo`, asociar la acción `clases_online`, redactar el mensaje indicando el paso a modalidad virtual y dejar el registro en la tabla `recomendaciones` con estado `pendiente`.

* **Criterio RF04 (Aprobación del Administrador de Sede):**
  * *Dado* que existe una recomendación en estado `pendiente`.
  * *Cuando* el Administrador de Sede pulsa el botón "Aprobar y Emitir Aviso" desde su panel de control.
  * *Entonces* el sistema debe actualizar el estado a `aprobada`, registrar la marca temporal y el ID de la autoridad, generar el registro en la tabla `avisos` y retornar código HTTP 200 en menos de 500 ms.

* **Criterio RF07 (Carga de Reporte Comunitario):**
  * *Dado* que un estudiante autenticado captura una fotografía de un acceso anegado en su celular.
  * *Cuando* confirma el envío del reporte con una descripción opcional.
  * *Entonces* el navegador debe comprimir la imagen en Base64, enviarla al endpoint `/api/reportes` y almacenarla en la base de datos con una fecha de retención máxima de 30 días, confirmando al usuario con un mensaje de éxito.

---

### 4. Determinación de Metodologías y Necesidades de Seguridad

#### a. Comparación de Metodologías

Para seleccionar el marco de trabajo idóneo que guíe el desarrollo del proyecto, se comparan tres enfoques reconocidos en la ingeniería de software:

| Criterio de Comparación | Metodología Cascada (Waterfall) | Metodología Kanban | Metodología Scrum (Seleccionada) |
| :--- | :--- | :--- | :--- |
| **Flexibilidad ante cambios** | Muy baja. Los requerimientos se congelan al inicio. | Alta. Los cambios se incorporan según capacidad de flujo. | **Muy Alta.** Adaptación continua mediante revisiones al final de cada Sprint. |
| **Frecuencia de entregas** | Una única entrega tardía al final del ciclo de vida. | Flujo continuo de tareas individuales sin ciclos fijos. | **Entregas regulares** de software operativo cada 1 a 2 semanas. |
| **Gestión de la incertidumbre** | Inadecuada para proyectos con validación de usuarios o APIs externas. | Buena para tareas de soporte o mantenimiento continuo. | **Excelente** para proyectos de innovación y prototipado rápido. |
| **Participación del cliente** | Limitada a las fases de inicio y cierre formal. | Continua, enfocada en priorizar el backlog del tablero. | **Activa y estructurada** en Sprint Planning, Reviews y Demos. |
| **Control de riesgos** | Alto riesgo de desfase respecto a las expectativas del cliente. | Riesgo moderado por falta de fechas límites estrictas. | **Mitigación temprana** al validar incrementos ejecutables reales. |

---

#### b. Selección y Justificación de la Metodología

Se selecciona un marco ágil basado en **Scrum adaptado**, estructurado en Sprints quincenales. Las razones que fundamentan esta decisión técnica y académica son:

1. **Naturaleza Iterativa de la Problemática:** El modelado de alertas ante eventos de la naturaleza requiere prototipar, simular y ajustar los umbrales meteorológicos en ciclos cortos. Scrum permite desplegar un producto mínimo viable (MVP) en el Sprint 1 y recibir retroalimentación directa de docentes y alumnos antes de la integración final.
2. **Alineación con las Evaluaciones Académicas:** La estructura de Sprints de Scrum calza de manera óptima con las entregas sumativas del ramo Proyecto Integrado (Sumativa 1: Diagnóstico; Sumativa 2: Diseño y Arquitectura; Sumativa 3: Implementación y Cierre).
3. **Visibilidad y Trazabilidad:** El uso de ceremonias ágiles (planificación, refinamiento del backlog e inspección) asegura que cada requerimiento funcional responda a un valor medible para Sede Maipú, evitando el desperdicio de esfuerzo en funcionalidades accesorias.

---

#### c. Seguridad y Razonamiento Ético

De acuerdo con el Criterio de Evaluación 1.1.5 de la Guía ABPro, el software debe incorporar controles de seguridad técnica y responder a un imperativo ético incuestionable:

##### 1. Necesidades de Seguridad Técnica Informática
* **Principio de Mínimo Privilegio y Segregación de Funciones:** La arquitectura separa tajantemente las atribuciones directivas de las operativas. Ningún usuario no autorizado puede emitir comunicados institucionales que generen alarma pública o ausentismo injustificado.
* **Integridad y No Repudio en las Decisiones:** La tabla de `historial` y el enlace estricto de claves foráneas entre `evaluaciones`, `recomendaciones` y `avisos` aseguran una cadena de custodia transparente: se registra quién aprobó cada aviso, en qué segundo y basándose en qué datos exactos de lluvia y viento.
* **Protección de Datos y Privacidad por Diseño (*Privacy by Design*):** Los reportes fotográficos de la comunidad estudiantil se depuran automáticamente a los 30 días, evitando el almacenamiento injustificado de imágenes o datos personales.
* **Seguridad en la Capa de Borde (*Edge Security*):** Al alojarse sobre Cloudflare Workers, la plataforma hereda protección automática contra ataques de denegación de servicio distribuido (DDoS) y filtrado de tráfico malicioso.

##### 2. Razonamiento Ético Profesional y Responsabilidad Social
* **Protección de la Vida y la Integridad Física:** El propósito fundamental del sistema no es meramente administrativo, sino humanitario y preventivo. Evitar que estudiantes vulnerables queden varados en paraderos anegados de Maipú a altas horas de la noche o en la madrugada constituye un deber ético del ingeniero informático al servicio de su comunidad.
* **Veracidad y Prevención de Pánico Colectivo:** La emisión descontrolada de alertas falsas puede colapsar el sistema de transporte o perjudicar el rendimiento académico. El diseño impone un filtro humano obligatorio (la validación del Administrador de Sede), garantizando que la tecnología asista a la autoridad sin suplantar la prudencia humana.
* **Equidad e Inclusión Digital:** La elección de una PWA liviana en lugar de una aplicación nativa pesada responde a un criterio ético de accesibilidad: no discrimina a estudiantes con teléfonos inteligentes de gama baja o planes de datos limitados.

---

## CONCLUSIONES

1. **Eficacia del Diagnóstico:** Se ha identificado con claridad la brecha existente en INACAP Sede Maipú: la falta de una herramienta tecnológica que conecte en tiempo real los pronósticos climáticos con los protocolos directivos de decisión, transformando un proceso tradicionalmente reactivo en una respuesta preventiva y automatizada.
2. **Consistencia de los Requerimientos:** La descomposición en 10 Requerimientos Funcionales y 6 Requerimientos No Funcionales proporciona una hoja de ruta técnica precisa, asegurando que la solución sea escalable, segura y medible bajo métricas de ingeniería de software.
3. **Solvencia de la Arquitectura Propuesta:** La adopción de tecnologías Serverless en el borde (Cloudflare Workers + D1) resuelve las restricciones presupuestarias del proyecto sin comprometer la alta disponibilidad (99.9%) ni los tiempos de respuesta exigidos (<250 ms).
4. **Idoneidad Metodológica:** La justificación de Scrum adaptado garantiza un flujo continuo de entregas verificables, mitigando los riesgos del proyecto y asegurando el cumplimiento estricto de las rúbricas de evaluación del ramo.
5. **Compromiso Ético:** El sistema sitúa la seguridad de las personas en el centro del diseño de software, demostrando que la ingeniería informática es una disciplina de impacto directo en el bienestar de la sociedad.

---

## REFERENCIAS BIBLIOGRÁFICAS

* Beck, K., Beedle, M., van Bennekum, A., Cockburn, A., Cunningham, W., Fowler, M., ... & Thomas, D. (2001). *Manifesto for Agile Software Development*. Agile Alliance.
* Cloudflare. (2026). *Cloudflare Workers and D1 Database Documentation*. Cloudflare Docs. Recuperado de https://developers.cloudflare.com/
* IEEE Computer Society. (2014). *Guide to the Software Engineering Body of Knowledge (SWEBOK Guide V3.0)*. IEEE.
* INACAP. (2026). *Guía de Trabajo 1: Diagnóstico del Problema Informático (ABPro Unidad 1)*. Área Académica Tecnologías de Información y Ciberseguridad. Código Asignatura: TIHV43.
* Open-Meteo. (2026). *Free Weather Forecast API Documentation*. Open-Meteo GmbH. Recuperado de https://open-meteo.com/
* Pressman, R. S., & Maxim, B. R. (2020). *Software Engineering: A Practitioner's Approach* (9th ed.). McGraw-Hill Education.
* Sommerville, I. (2016). *Software Engineering* (10th ed.). Pearson.

---

## ANEXOS

### Anexo 1: Repositorio y Arquitectura del Código Fuente
El código fuente completo del prototipo funcional, scripts de base de datos D1 y pruebas se encuentra estructurado en el repositorio del proyecto:
* **Ruta de Archivos:** `alerta-sede/`
  * `src/index.ts`: API REST y ejecutor de tareas horarias programadas (*Cron Trigger*).
  * `src/riesgo.ts`: Motor de inferencia de riesgos climáticos y cálculo de ventanas móviles de 24h.
  * `src/canal.ts`: Patrón Adaptador para la segregación entre el simulador y la App INACAP oficial.
  * `schema.sql`: Estructura relacional de 8 tablas con restricciones de integridad referencial.
  * `public/`: Progressive Web App (PWA) con diseño responsivo y modo offline.

### Anexo 2: Modelo de Datos Relacional (Entidad-Relación Resumido)
* `usuarios`: Almacena credenciales de prueba, nombre y roles (`admin_sede`, `comunidad`, `admin_ti`).
* `umbrales`: Registro de límites métricos territoriales para lluvia en 24h, lluvia por hora y ráfagas de viento.
* `evaluaciones`: Bitácora horaria del estado meteorológico calculado.
* `recomendaciones`: Propuestas de acción institucional asociadas a cada evaluación.
* `avisos`: Alertas aprobadas y emitidas a la comunidad.
* `reportes`: Reportes ciudadanos con imagen comprimida y fecha de caducidad.
* `historial`: Registro cronológico inmutable de auditoría para todas las operaciones críticas.
