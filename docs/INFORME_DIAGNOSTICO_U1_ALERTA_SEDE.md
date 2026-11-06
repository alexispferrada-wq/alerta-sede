# INFORME DE DIAGNÓSTICO DEL PROBLEMA INFORMÁTICO (EVALUACIÓN SUMATIVA 01)

* **Proyecto:** Alerta Sede · Sistema Integral de Alerta Temprana y Gestión de Contingencias del Entorno (Lluvias, Protestas, Accidentes, Noticias y Reportes de Alumnos) para INACAP Sede Maipú
* **Institución:** INACAP Sede Maipú
* **Área Académica:** Tecnologías de Información y Ciberseguridad
* **Asignatura:** Proyecto Integrado (`TIHV43`)
* **Sección:** TIHV43
* **Nombre del Docente:** Manuel Esteban Rojas Villarroel
* **Estudiante:** Alexis Ferrada Pérez
* **Fecha de Entrega:** 5 de noviembre de 2026

---

## RESUMEN EJECUTIVO

El presente informe corresponde a la **Etapa I (Unidad 1: Diagnóstico del Problema Informático)** de la asignatura **Proyecto Integrado (`TIHV43`)**. Su objetivo es levantar, analizar y estructurar desde cero la problemática multidimensional que afecta a la comunidad educativa de **INACAP Sede Maipú** ante **eventos disruptivos en el entorno urbano de la sede (lluvias torrenciales y anegamientos, protestas y cortes de tránsito, accidentes viales graves, noticias/cortes de servicios comunales y contingencias de transporte público)**, definiendo los requerimientos funcionales, no funcionales, historias de usuario, análisis de costos versus presupuesto con **contabilización rigurosa de Horas-Hombre (HH)**, planificación a **9 semanas**, marco metodológico de **Ingeniería de Software Aumentada** y lineamientos de seguridad TI para la solución propuesta: **"Alerta Sede"**.

Actualmente, cuando ocurren contingencias graves en la comuna de Maipú —ya sean temporales climáticos que inundan los accesos peatonales, protestas o desvíos en Av. Pajaritos y Metro Santiago Bueras, accidentes vehiculares en Autopista Américo Vespucio o cortes masivos de suministro eléctrico— el análisis de la situación se realiza de forma manual y fragmentada. Debido a esto, las decisiones y avisos institucionales de suspensión presencial o paso a clases online suelen emitirse de manera reactiva, cuando gran parte de los estudiantes y docentes ya salieron de sus domicilios o se encuentran atrapados en el transporte público.

A partir del diagnóstico efectuado (aplicando la **Técnica de los 5 Porqués**, planificación de entrevistas, encuestas y observación en terreno), se concibe el **ADN integral de Alerta Sede**: un sistema de alerta temprana multi-riesgo que articula **5 fuentes de información del entorno**:
1. **🌧️ Contingencias Climáticas y Lluvias:** Monitoreo horario de precipitaciones, acumulación en 24h, viento y anegamientos en los ejes viales de Sede Maipú.
2. **📢 Protestas y Manifestaciones:** Detección de cortes de calles, desvíos de transporte público RED y cierres de estaciones de Metro en torno a la sede.
3. **🚗 Accidentes Viales:** Colisiones en ejes de alta congestión (Av. Pajaritos, Vespucio Sur, Camino a Melipilla) que colapsan el acceso a la sede.
4. **📰 Noticias Comunales y Cortes de Suministro:** Avisos de emergencia comunal de Maipú, roturas de matrices de agua, cortes masivos de energía eléctrica y comunicados de Senapred/Delegación Presidencial.
5. **👥 Red Colaborativa de Alumnos y Docentes:** Reportes geolocalizados en terreno con fotografías categorizadas, retroalimentando en vivo el mapa de calor de incidentes.

La solución se estructura mediante un **Flujo de Escalamiento Institucional de Doble Botón (*Four-Eyes Principle*)**: el **Administrador de Operaciones de Sede** detecta la convergencia de eventos, formula la determinación operativa y presiona el **1.° Botón** (`Determinar y Elevar a Vicerrectoría`); mientras que el **Vicerrector de Sede**, desde su propia App móvil en «Modo Dirección», visa el impacto (4.120 alumnos) y ejecuta el **2.° Botón** con biometría FaceID (`Autorizar Suspensión y Despachar`), distribuyendo la notificación oficial en menos de 2 segundos a toda la comunidad.

Asimismo, respondiendo a las exigencias de gestión de proyectos, el esfuerzo humano se planificó bajo el paradigma de **Ingeniería de Software Aumentada (AI-Augmented Software Engineering)**: mientras el desarrollo artesanal tradicional demandaría **168 Horas-Hombre (HH)**, la aceleración técnica optimiza el esfuerzo a **108 Horas-Hombre netas** (12 HH/semana durante 9 semanas), generando un ahorro cuantificado de **60 HH (-35,7%)** y **$960.000 CLP**, gestionados mediante un tablero **Kanban en GitHub Projects (`Alerta Sede – Kanban`)**.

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
| **CAUSA RAÍZ** | **Conclusión del Diagnóstico** | **Ausencia de un sistema de alerta temprana e incidentes multi-riesgo (lluvias, protestas, accidentes, noticias comunales y reportes de alumnos) que conecte el estado del perímetro de Sede Maipú con un flujo de decisión escalonado (Admin de Sede y Vicerrectoría) y notifique oportunamente en la App de INACAP aprovechando la identificación institucional del usuario.** |

---

## DESARROLLO

### 1. Identificación de antecedentes

#### a. Objetivo del Proyecto

* **Objetivo General (OG):**  
  Diseñar y especificar la arquitectura de software de **Alerta Sede**, un sistema integral de alerta temprana ante contingencias críticas del entorno perimetral (**lluvias torrenciales y anegamientos, protestas y cortes viales, accidentes de tránsito, noticias comunales y reportes colaborativos de alumnos**) para **INACAP Sede Maipú**, integrado al ecosistema móvil de la comunidad educativa, que articule un flujo de escalamiento institucional con Doble Botón (Principio de Doble Control: Administrador de Operaciones y Vicerrector de Sede) y aproveche la identidad institucional del usuario para comunicar resoluciones preventivas certificadas en menos de 2 segundos antes del inicio del traslado hacia la sede.

* **Objetivos Específicos (OE):**
  1. **OE 1 (Autenticación y Segmentación RBAC):** *Diseñar e integrar el mecanismo de autenticación y control de acceso basado en roles (RBAC)*, utilizando la identidad institucional de INACAP (RUT y sede) para segmentar vistas y permisos (`Estudiante`, `Docente`, `Administrador de Operaciones`, `Vicerrector de Sede`) sin requerir registros externos ni almacenar credenciales sensibles.  
     **Métrica medible (SMART):** 100% de cobertura sobre los 4.302 usuarios de Sede Maipú (4.120 alumnos y 182 docentes) segmentados sin errores de asignación territorial y con 0 almacenamiento de contraseñas sensibles (principio de mínimo privilegio y Ley N° 19.628).
  2. **OE 2 (Ingesta y Monitoreo Multi-Riesgo Perimetral):** *Diseñar e implementar el módulo de ingesta y consolidación de datos perimetrales en tiempo real*, centralizando los 5 pilares críticos del entorno de Sede Maipú (precipitaciones Open-Meteo, bloqueos en Av. Pajaritos / Metro Bueras, accidentes en Vespucio Sur, alertas Senapred y reportes de la comunidad).  
     **Métrica medible (SMART):** Ingesta continua con ciclos de actualización cada 60 minutos en régimen normal y menor a 5 minutos ante alertas críticas, con umbral automático de disparo preventivo fijado en precipitaciones > 5.0 mm/h o interrupción del eje vial.
  3. **OE 3 (Gobernanza y Escalamiento Institucional con Doble Botón):** *Implementar el flujo de gobernanza y escalamiento jerárquico bajo el Principio de Doble Control (Four-Eyes Principle)*, estructurando el 1.° Botón de Determinación Operativa para el Administrador de Sede y el 2.° Botón de Autorización Directiva con validación biométrica FaceID para el Vicerrector de Sede.  
     **Métrica medible (SMART):** Reducción del tiempo de ciclo de toma de decisiones y despacho de 45-60 minutos a menos de 60 segundos netos, garantizando el 100% de no repudio legal mediante firma biométrica auditable con estricto apego a la Ley Marco de Ciberseguridad N° 21.663.
  4. **OE 4 (Difusión Masiva Push de Baja Latencia):** *Desarrollar el subsistema de notificación push masiva de alta concurrencia y baja latencia*, asegurando la entrega inmediata de la alerta oficial certificada (con doble firma institucional y canalización a Teams) a la comunidad educativa.  
     **Métrica medible (SMART):** Latencia de entrega garantizada menor a 2.0 segundos despachada concurrentemente a los 4.302 dispositivos de Sede Maipú, manteniendo una tasa de entrega exitosa superior al 99.5%.
  5. **OE 5 (Red Colaborativa de Alumnos y Feed en Tiempo Real):** *Habilitar el canal de comunicación bidireccional y crowdsourcing verificado*, permitiendo a estudiantes y docentes en trayecto reportar incidentes perimetrales con evidencia fotográfica geolocalizada y consultar el estado del entorno en un feed comunitario.  
     **Métrica medible (SMART):** Procesamiento, compresión y publicación del reporte en feed en menos de 1.5 segundos, con una tasa del 100% de sanitización y eliminación de metadatos EXIF privados (protección estricta de identidad según Ley N° 19.628).
  6. **OE 6 (Gestión del Ciclo de Vida y Productividad Técnica):** *Planificar, gestionar y verificar el esfuerzo técnico mediante el modelo Kanban estándar de 3 columnas (Por hacer, Haciendo, Terminado) y el modelo de Ingeniería de Software Aumentada*, controlando rigurosamente las horas-hombre y el presupuesto.  
     **Métrica medible (SMART):** Cumplimiento estricto de las 9 semanas exactas (63 días corridos), 108 Horas-Hombre (HH) netas estimadas (ahorro cuantificado del 35,7% frente a las 168 HH tradicionales) y 0 desviación sobre el presupuesto planificado de $2.079.000 CLP.

#### Génesis de los Objetivos Específicos: ¿Cómo se gestó cada OE?

Para garantizar la coherencia metodológica del proyecto, ningún Objetivo Específico surge de manera aislada. Cada uno se gestó de forma empírica a partir de una Causa Raíz diagnosticada con los 5 Porqués, un requerimiento levantado en la entrevista con Operaciones o un hallazgo crítico de la encuesta a la comunidad:

| Objetivo Específico | ¿Cómo y a partir de qué hallazgo se gestó? | Instrumento de Origen | Métrica de Medición SMART |
|---|---|---|---|
| **OE 1: Autenticación y Segmentación RBAC** | Se gestó al constatar que hoy no se puede diferenciar a los alumnos de Sede Maipú de otras sedes y que los estudiantes rechazan registrarse en plataformas externas. Se resolvió reutilizar la identidad institucional (RUT/Sede) para gobernar los 4 roles. | 5 Porqués (Causa 1) y Encuesta a Alumnos (P1). | 100% de los 4.302 usuarios segmentados; 0 credenciales sensibles guardadas. |
| **OE 2: Ingesta y Monitoreo Multi-Riesgo** | Se gestó a partir del diagnóstico de que Operaciones monitorea de forma reactiva, manual y por WhatsApps informales de guardias, sin umbrales técnicos que alerten antes de que Av. Pajaritos colapse por lluvia. | Entrevista a Operaciones (P1 y P3) y Observación Terreno. | Refresco cada 60 min (o < 5 min en crisis); disparo automático ante > 5.0 mm/h. |
| **OE 3: Gobernanza Doble Botón** | Se gestó al evidenciar que las llamadas y consultas entre Operaciones y Vicerrectoría demoran entre 45 y 60 min. Don Patricio Gómez exigió que la alerta masiva no la lance cualquiera, requiriendo validación biométrica directiva. | Entrevista a Operaciones (P2 y P5: Doble Control). | Ciclo de decisión reducido de 45-60 min a < 60 seg; 100% de no repudio legal (Ley 21.663). |
| **OE 4: Difusión Masiva Push (< 2s)** | Se gestó ante el hallazgo de que el 92% de la comunidad se entera tarde de las suspensiones cuando ya van en viaje. Se requirió que el celular vibre con una notificación push antes de que salgan de sus casas. | Encuesta Estudiantil (P2 y P4: Notificación en App). | Latencia menor a 2.0 segundos a 4.302 usuarios; entrega exitosa > 99.5%. |
| **OE 5: Red Colaborativa de Alumnos** | Se gestó porque la administración no tiene cámaras en todas las esquinas colapsadas. El 81% de los alumnos declaró disposición a subir fotos del entorno vial si la App protege y anonimiza sus rostros y datos privados. | Encuesta Estudiantil (P5) y Observación en Terreno. | Publicación en feed en < 1.5 s; 100% de sanitización de metadatos EXIF (Ley 19.628). |
| **OE 6: Gestión Kanban y 108 HH** | Se gestó ante la restricción inamovible de 9 semanas y presupuesto acotado ($2.079.000 CLP). El desarrollo tradicional de 168 HH sobrepasaría los tiempos; se requirió Ingeniería Aumentada y Kanban para optimizar 60 HH. | Plan de Proyecto ABPro U1 y Matriz de Costos. | Cumplimiento en 9 semanas exactas; 108 HH netas; 0 desviación presupuestaria. |

#### b. Alcance

* **Incluye (Dentro del Alcance) — Los 5 Pilares del ADN del Proyecto:**
  * **Pilar 1 (Clima y Lluvias):** Ingesta horaria de datos meteorológicos abiertos (precipitación horaria, acumulada en 24h, viento) para las coordenadas de INACAP Sede Maipú.
  * **Pilar 2 (Protestas y Orden Público):** Módulo de registro y difusión de eventos de manifestación o cortes de vías colindantes a la sede (Av. Pajaritos, Metro Santiago Bueras).
  * **Pilar 3 (Accidentes de Tránsito):** Alertas de colisiones graves o cortes viales en nudos críticos de acceso (Vespucio Sur, Camino a Melipilla).
  * **Pilar 4 (Noticias y Servicios Comunales):** Registro de cortes masivos de energía/agua potable en la comuna y comunicados oficiales de Senapred/Delegación Presidencial.
  * **Pilar 5 (Reportes de Alumnos en Terreno):** Captura de evidencia fotográfica colaborativa subida por estudiantes en trayecto, con compresión y categorización automática.
  * **Flujo de Escalamiento Directivo (Doble Botón):** Determinación del Administrador de Sede (1.° Botón) y visación del Vicerrector en la App (2.° Botón).
  * **Simulador Funcional App INACAP:** Interfaz móvil PWA desacoplada mediante patrón Adaptador.

* **Excluye (Fuera del Alcance):**
  * **Intervención en servidores productivos centrales de INACAP:** Por seguridad informática institucional, se construye un simulador desacoplado listo para homologación futura vía API.
  * **Servicios de mensajería SMS pagada o llamados telefónicos masivos.**
  * **Modificación de notas, horarios curriculares o registros de asistencia académica.**

#### c. Stakeholders

| Categoría / Rol | Actor / Interesado | Interés y Participación en el Proyecto |
|---|---|---|
| **Cliente / Sponsor** | Administración de **INACAP Sede Maipú** | Autoridad encargada de decidir y comunicar alertas preventivas o cambios a modalidad online ante emergencias climáticas. |
| **Docente Evaluador** | **Manuel Esteban Rojas Villarroel** | Docente de la asignatura Proyecto Integrado; evalúa los entregables académicos según pauta institucional. |
| **Equipo Responsable** | **Alexis Ferrada Pérez** | Diagnóstico, levantamiento de requerimientos, gestión del tablero Kanban en GitHub, diseño y desarrollo del prototipo en 9 semanas. |
| **Usuario Final: Estudiante** | Estudiantes de **INACAP Sede Maipú** | Ingresan con su usuario de la App de INACAP (que ya identifica su RUT y su sede), reciben las alertas de Sede Maipú y reportan anegamientos del entorno. |
| **Usuario Final: Docente** | Docentes de **INACAP Sede Maipú** | Reciben confirmación oportuna sobre la modalidad de sus clases (presencial u online) y el estado de los accesos a la sede. |
| **Usuario Final: Admin TI** | Encargado TI de Sede | Configura los umbrales meteorológicos críticos de Maipú y ejecuta simulaciones de prueba. |

#### d.1. Integración de Buenas Prácticas de la Industria en Gestión TI (Criterio 1.1.1.1)

El diagnóstico y diseño de **Alerta Sede** se fundamenta en marcos y estándares internacionales reconocidos por la industria tecnológica:
1. **ITIL 4 (Information Technology Infrastructure Library) - Gestión de Incidentes y Continuidad:** Define el protocolo de escalamiento jerárquico ante eventos de crisis perimetral. Clasifica los bloqueos de tránsito o temporales como incidentes de impacto mayor sobre la continuidad del servicio educativo, estableciendo canales de comunicación unificados.
2. **ISO 22301:2019 (Sistemas de Gestión de Continuidad del Negocio - SGCN):** Proporciona la estructura para evaluar el impacto en el negocio (BIA) ante contingencias externas, garantizando que la sede mantenga la operación formativa mediante la conmutación a modalidad online sincrónica (Microsoft Teams).
3. **Principio de Doble Control (*Four-Eyes Principle*):** Buena práctica de gobernanza corporativa y seguridad operacional que exige que ninguna alerta crítica sea despachada a la comunidad de forma unilateral, requiriendo la determinación de Operaciones y la visación formal de Vicerrectoría.

#### d.2. Tendencias de TI Actuales y su Impacto en el Proyecto (Criterio 1.1.1.2)

La solución capitaliza cuatro tendencias tecnológicas de vanguardia que transforman la viabilidad del proyecto:
1. **Metodología de Ingeniería de Software Aumentada (*AI-Augmented Software Engineering* - Gartner/IEEE):** Adopción de modelos de asistencia inteligente para acelerar el andamiaje, el análisis sintáctico de requerimientos y la suite de pruebas unitarias, optimizando el esfuerzo de 168 a **108 HH netas** (-35,7%) en un plazo acotado de 9 semanas.
2. **Arquitecturas Orientadas a Eventos en Tiempo Real (*Event-Driven Architecture* y Cloud Messaging):** Uso de WebSockets y Firebase Cloud Messaging (FCM) para entregar alertas push con latencias inferiores a 2 segundos a 4.120 dispositivos de forma simultánea.
3. **Internet de las Cosas Hiperlocal (*Hyperlocal Edge IoT Sensing*):** Integración de micro-estaciones climáticas y APIs de tráfico en tiempo real, permitiendo monitorear las condiciones perimetrales exactas en un radio de 1.5 km alrededor de Sede Maipú.
4. **Inteligencia Colectiva y Crowdsourcing Verificado (*Verified Crowdsourced Reporting*):** Mecanismos comunitarios donde los usuarios en tránsito aportan evidencia fotográfica geolocalizada, filtrada por algoritmos de detección de anomalías y moderación de contenido.

#### d.3. Matriz de Priorización de Necesidades TI del Negocio (Criterio 1.1.1.3)

Para asegurar el máximo impacto en el negocio con los recursos disponibles, las necesidades de TI identificadas se priorizan mediante el método **MoSCoW** cruzado con la **Matriz de Impacto vs. Urgencia**:

| Necesidad TI del Negocio | Nivel de Impacto | Nivel de Urgencia | Clasificación MoSCoW | Justificación en el Negocio Institucional |
|---|---|---|---|---|
| **Consola Multi-Riesgo en Tiempo Real** | Crítico (Alto) | Inmediata (Alta) | **Must Have** *(Obligatorio)* | Permite al Administrador de Sede detectar a tiempo la confluencia de lluvia, cortes y protestas. |
| **Flujo de Doble Botón (Escalamiento)** | Crítico (Alto) | Inmediata (Alta) | **Must Have** *(Obligatorio)* | Protege la gobernanza institucional y evita falsas alarmas que suspendan clases erróneamente. |
| **Despacho Push Masivo (<2 segundos)** | Crítico (Alto) | Inmediata (Alta) | **Must Have** *(Obligatorio)* | Avisa a 4.120 alumnos y 182 docentes antes de que salgan de sus hogares hacia la sede. |
| **Identificación Institucional RBAC** | Alto | Media | **Must Have** *(Obligatorio)* | Evita registros externos y asigna vistas según rol (Alumno, Docente, Admin, Vicerrector). |
| **Reporte Colaborativo con Fotografía** | Medio | Media | **Should Have** *(Deseable)* | Permite a los alumnos advertir sobre paraderos colapsados o micros que no pasan. |
| **Auditoría Criptográfica (Ley 21.663)** | Alto | Planificada | **Could Have** *(Secundario)* | Genera bitácoras inmutables (SHA-256) para rendición de cuentas ante Rectoría y autoridades. |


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
| **Hito 2** | **Semana 2** | Levantamiento de Datos, Historias de Usuario (`HDU_Inacap.xlsx`), Costos vs. Presupuesto y Entrega **Evaluación Sumativa 01**. | 05/11/2026 | **Terminado** |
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

### Registro de Aplicación de Instrumentos (Entrevistas y Encuestas Emuladas)

Para validar empíricamente la problemática y levantar requerimientos fidedignos con la realidad operativa de **INACAP Sede Maipú**, se ejecutó la emulación formal de los instrumentos de diagnóstico:

#### 1. Transcripción de la Entrevista Semiestructurada (Don Patricio Gómez - Operaciones)
* **Entrevistado:** Don Patricio Gómez · Coordinador de Operaciones y Servicios Generales, INACAP Sede Maipú.
* **Entrevistador:** Alexis Ferrada Pérez · Analista y Tesista, Proyecto Integrado.
* **Fecha y Lugar:** 28 de octubre de 2026 · Oficinas de Operaciones, Sede Maipú.

**Transcripción del Diálogo:**
* **Alexis Ferrada:** *Don Patricio, buenas tardes. Para el diagnóstico del proyecto Alerta Sede, ¿cómo monitorean hoy las condiciones climáticas y el entorno vial de la sede en días de temporal?*
* **Patricio Gómez:** *Hola Alexis. Hoy el monitoreo es completamente manual e informal. Miramos los noticieros matinales, aplicaciones meteorológicas genéricas en el teléfono y dependemos de lo que nos reportan por WhatsApp los guardias de los accesos de Av. Pajaritos. No tenemos una plataforma unificada ni umbrales automáticos.*
* **Alexis Ferrada:** *¿Quién toma la decisión final de suspender clases presenciales o pasar a formato online y cuánto demora ese proceso?*
* **Patricio Gómez:** *Operaciones recopila los datos y se los presenta a la Dirección y al Vicerrector de Sede. El Vicerrector es la única autoridad con potestad para decretar la suspensión o cambio a clases online. Actualmente, entre cruzar llamadas, verificar si el agua tapó el paso peatonal y redactar el comunicado, el proceso toma entre 45 minutos y más de una hora. Para cuando sale el aviso, la mitad de los alumnos ya están en camino o mojados en el paradero.*
* **Alexis Ferrada:** *¿Qué indicadores cuantitativos requeriría usted para tomar una determinación operativa en menos de 2 minutos?*
* **Patricio Gómez:** *Principalmente tres cosas: 1) Milímetros de lluvia por hora: si caen más de 5 mm/h en Maipú, el colector de Pajaritos colapsa. 2) Estado del transporte público: cortes en estación Metro Santiago Bueras o desvíos de microbuses RED. 3) Reportes fotográficos reales del perímetro de la sede para constatar el anegamiento.*
* **Alexis Ferrada:** *Si el sistema le ofrece un flujo automatizado en la App de INACAP, ¿qué requisitos de control institucional exigiría?*
* **Patricio Gómez:** *Exigiría un principio de doble control: yo como Administrador de Sede formulo la propuesta y aprieto un primer botón de 'Determinar y Elevar', pero la orden masiva a los celulares de los alumnos sólo se despacha si el Vicerrector de Sede visa y aprieta el segundo botón con su autenticación biométrica FaceID. Así se garantiza que no haya falsas alarmas y se respeta la jerarquía institucional.*

#### 2. Tabulación y Resultados de la Encuesta Estructurada (Muestra: 120 Estudiantes y 15 Docentes)
* **P1. Dependencia de Transporte Público:** El 87% de los consultados depende del transporte público (Metro Línea 5 y microbuses RED por Av. Pajaritos / Vespucio Sur).
* **P2. Tiempo de Traslado:** El 68% tarda más de 45 minutos en llegar a la sede, y un 34% más de 60 minutos.
* **P3. Notificación Tardía:** El 92% declara haberse enterado de una suspensión o anegamiento grave cuando ya había salido de su hogar o estaba en tránsito.
* **P4. Notificación en App INACAP:** El 98% considera altamente prioritario recibir una alerta push directa en la App de INACAP con al menos 2 horas de anticipación.
* **P5. Colaboración Ciudadana con Fotos:** El 81% de los estudiantes manifestó disposición a capturar y subir fotos del estado de los accesos si la aplicación anonimiza automáticamente sus datos y rostros.

#### 3. Hallazgos Críticos de la Observación en Terreno (Perímetro INACAP Sede Maipú)
* **Punto Crítico 1 (Av. Pajaritos con Esquina Blanca):** Colapso habitual de sumideros peatonales; el agua sobrepasa la solera impidiendo el cruce seguro hacia el acceso principal.
* **Punto Crítico 2 (Paradero RED e Intermodal Metro Santiago Bueras):** Congestión masiva de pasajeros ante anegamiento de calzadas o interrupción del servicio de Metro.
* **Punto Crítico 3 (Acceso Poniente y Estacionamientos):** Acumulación de aguas lluvia por desnivel topográfico, afectando a docentes y estudiantes que se desplazan en vehículo.

#### a. Cronograma General del Proyecto (9 Semanas)

El proyecto Alerta Sede tiene una duración total de **9 semanas (63 días corridos, desde el 22 de octubre hasta el 24 de diciembre de 2026)**, estructurado de forma secuencial e iterativa conforme al ciclo de vida del proyecto y las fases formativas institucionales:

| Tarea / Fase del Proyecto | Inicio | Fin | Duración | Dependencias |
|---|---|---|---|---|
| **Fase 1: Definición del Proyecto y Diagnóstico de Causa Raíz** (Semana 1) | 22/10/2026 | 29/10/2026 | 7 días (1 sem) | Ninguna |
| **Fase 2: Levantamiento de Requerimientos y Datos de Interés** (Semana 2) | 30/10/2026 | 05/11/2026 | 7 días (1 sem) | Fase 1: Definición del Proyecto |
| **Fase 3: Especificación de Necesidades y Prototipado del Flujo** (Semanas 3-4) | 06/11/2026 | 19/11/2026 | 14 días (2 sem) | Fase 2: Levantamiento de Requerimientos |
| **Fase 4: Diseño de Arquitectura, Integración de Fuentes y Seguridad** (Semanas 5-6) | 20/11/2026 | 03/12/2026 | 14 días (2 sem) | Fase 3: Especificación de Necesidades |
| **Fase 5: Verificación Técnica, Auditoría QA y Simulacros de Crisis** (Semanas 7-8) | 04/12/2026 | 17/12/2026 | 14 días (2 sem) | Fase 4: Diseño de Arquitectura |
| **Fase 6: Consolidación, Cierre del Proyecto y Defensa Final** (Semana 9) | 18/12/2026 | 24/12/2026 | 7 días (1 sem) | Fase 5: Verificación Técnica |

---

### 3. Especificación de las necesidades

#### a. Descripción General del Ecosistema Multi-Riesgo

**Alerta Sede** se concibe como un centro integral de contingencia temprana para **INACAP Sede Maipú**, integrado en la experiencia de la **App de INACAP**:
1. **Identificación transparente por usuario INACAP:** El alumno o docente ingresa con su cuenta institucional cotidiana, que asocia su RUT y sede (Sede Maipú), filtrando automáticamente las alertas relevantes.
2. **Centro de Monitoreo Multi-Incidente (Lluvia, Protestas, Accidentes, Noticias):** El sistema recopila continuamente datos de APIs climáticas, reportes de tráfico/metro, alertas comunales y reportes de la comunidad educativa.
3. **Flujo de Escalamiento con Doble Botón (Doble Control):**
   * *1.° Paso:* El **Administrador de Operaciones** evalúa la situación en terreno y ejecuta el **1.° Botón** (`Determinar y Elevar a Vicerrectoría`).
   * *2.° Paso:* El **Vicerrector de Sede** recibe la solicitud en su teléfono móvil («Modo Dirección») y ejecuta el **2.° Botón** con validación biométrica FaceID (`Autorizar Suspensión y Despachar a Sede`).
4. **Difusión Masiva y Feed de Reportes de Alumnos:** En menos de 2 segundos la alerta oficial se publica en las pantallas de los 4.120 alumnos y docentes, quienes además pueden ver y aportar reportes con fotografía clasificados por categoría.

#### b. Épicas e Historias de Usuario (Product Backlog Priorizado)

Siguiendo la Actividad 3 de la Guía ABPro U1, se definen **4 Épicas** y **7 Historias de Usuario clave** (documentadas en la planilla `docs/HDU_Inacap.xlsx`), priorizadas con el método **MoSCoW**:

* **Épica 1:** Identificación Institucional y Notificaciones en la App de INACAP.
* **Épica 2:** Monitoreo Multi-Riesgo (Lluvia, Protestas, Accidentes, Noticias) y Decisión Operativa.
* **Épica 3:** Escalamiento Directivo y Autorización de Vicerrectoría (Doble Botón).
* **Épica 4:** Red Colaborativa de Reportes de Estudiantes con Fotografía.

| ID | Épica | Enunciado de la Historia de Usuario (`Como... Quiero... Para...`) | Prioridad MoSCoW |
|---|---|---|---|
| **HDU-01** | Épica 1 | **Como** estudiante o docente de INACAP, **quiero** que el sistema me identifique automáticamente con mi usuario institucional (RUT y Sede Maipú), **para** recibir las alertas de mi sede sin registros adicionales. | **Must Have** *(Debe tener)* |
| **HDU-02** | Épica 2 | **Como** Administrador de Sede, **quiero** monitorear en un solo panel los incidentes del entorno (lluvias, protestas, accidentes viales y noticias comunales), **para** evaluar de forma integral el riesgo de traslado de los estudiantes. | **Must Have** *(Debe tener)* |
| **HDU-03** | Épica 2 | **Como** Administrador de Sede, **quiero** presionar el 1.° Botón de determinación operativa, **para** elevar formalmente la propuesta de suspensión a la Vicerrectoría. | **Must Have** *(Debe tener)* |
| **HDU-04** | Épica 3 | **Como** Vicerrector de Sede, **quiero** revisar la propuesta en mi App móvil y ejecutar el 2.° Botón de autorización con FaceID, **para** despachar oficialmente el cambio a clases online a toda la sede en 2 segundos. | **Must Have** *(Debe tener)* |
| **HDU-05** | Épica 1 | **Como** estudiante o docente, **quiero** visualizar en la App la alerta oficial con certificación de doble firma (Admin de Sede y Vicerrector), **para** tener certeza total sobre la modalidad de clases antes de salir de casa. | **Must Have** *(Debe tener)* |
| **HDU-06** | Épica 4 | **Como** estudiante en trayecto, **quiero** subir un reporte con foto categorizado en lluvia, protesta, accidente o metro, **para** alertar a mis compañeros y aportar evidencia en tiempo real a la sede. | **Should Have** *(Debería tener)* |
| **HDU-07** | Épica 2 | **Como** Administrador TI, **quiero** configurar umbrales climáticos y categorías de incidentes, **para** calibrar la sensibilidad del sistema y realizar simulaciones. | **Could Have** *(Podría tener)* |

#### c. Requerimientos Funcionales (RF)

Los requerimientos funcionales especifican el comportamiento, las acciones y las transformaciones de datos que el sistema **Alerta Sede** debe ejecutar obligatoriamente para cumplir los Objetivos del Negocio:

| Código | Nombre del Requerimiento | Descripción Técnica Detallada (IEEE 830 / ISO 29148) | Objetivo Específico | Prioridad MoSCoW |
|---|---|---|:---:|:---:|
| **RF01** | Autenticación y Control de Acceso RBAC | El sistema debe autenticar al usuario mediante sus credenciales institucionales INACAP y segmentar sus permisos y vistas según su rol (`Estudiante`, `Docente`, `Administrador de Operaciones`, `Vicerrector de Sede`), filtrando automáticamente por Sede Maipú. | **OE 1** | **Must Have** |
| **RF02** | Ingesta de Datos Multi-Riesgo (5 Pilares) | El sistema debe recolectar y centralizar continuamente datos de 5 vectores: 1) Lluvia/Viento (Open-Meteo), 2) Protestas en Pajaritos/Metro Bueras, 3) Accidentes en Vespucio Sur, 4) Avisos Senapred/Comunales, y 5) Reportes en terreno. | **OE 2** | **Must Have** |
| **RF03** | Evaluación y Semáforo de Riesgo | El sistema debe consolidar las variables perimetrales y calcular el índice de riesgo de traslado asignando un estado visual: Verde (Normal), Amarillo (Preventivo) o Rojo (Contingencia Crítica). | **OE 2** | **Must Have** |
| **RF04** | 1.° Botón: Determinación Operativa | El sistema debe permitir al Administrador de Sede presionar `[⚡ 1.° BOTÓN: DETERMINAR Y ELEVAR]`, generando la solicitud formal #2026-088 y colocándola en estado *"Pendiente de Visación"*. | **OE 3** | **Must Have** |
| **RF05** | 2.° Botón: Autorización con FaceID | El sistema debe permitir al Vicerrector de Sede visar la solicitud en su App («Modo Dirección») y ejecutar `[🛡️ 2.° BOTÓN: AUTORIZAR SUSPENSIÓN Y DESPACHAR]` validado mediante biometría FaceID/Huella. | **OE 3** | **Must Have** |
| **RF06** | Despacho Push Masivo Certificado | El sistema debe gatillar el despacho masivo de la notificación push oficial a los 4.120 alumnos y 182 docentes en menos de 2 segundos, mostrando la doble firma (Operaciones + Vicerrectoría) y enlace a Teams. | **OE 4** | **Must Have** |
| **RF07** | Feed Comunitario de Incidentes Filtrable | El sistema debe desplegar un muro en vivo de contingencias del perímetro de Maipú con selector de filtros por categoría (*Todas*, *Lluvia*, *Protestas*, *Tránsito*, *Noticias*, *Comunidad*). | **OE 5** | **Should Have** |
| **RF08** | Módulo de Reporte Ciudadano con Foto | El sistema debe permitir a los alumnos en trayecto reportar incidentes capturando una fotografía geolocalizada con descripción, validando que el GPS se ubique en el perímetro de 1.5 km de Sede Maipú. | **OE 5** | **Should Have** |
| **RF09** | Registro Inmutable de Auditoría (Ley 21.663) | El sistema debe registrar en una bitácora inmutable cada determinación y autorización de crisis, capturando marca temporal RFC 3161, RUT autorizador, hash SHA-256 de la resolución e IP de origen. | **OE 3 / OE 6** | **Must Have** |

#### d. Requerimientos No Funcionales (RNF) Clasificados bajo Norma ISO/IEC 25010

Los requerimientos no funcionales definen los atributos de calidad, rendimiento y restricciones operacionales del software, estructurados conforme a las 8 características del estándar internacional **ISO/IEC 25010 (System and Software Quality Models)**:

| Código | Característica ISO/IEC 25010 | Subcaracterística | Especificación Cuantitativa y Criterio de Medición | Objetivo Específico |
|---|---|---|---|:---:|
| **RNF01** | **Eficiencia de Desempeño** | Comportamiento temporal | **Latencia Push < 2.0 segundos:** El despacho masivo de la alerta oficial debe ser recibido por al menos el 95% de los 4.120 dispositivos activos en un tiempo menor o igual a 2 segundos tras la autorización biométrica del Vicerrector. | **OE 4** |
| **RNF02** | **Eficiencia de Desempeño** | Capacidad / Concurrencia | **Soporte de Concurrencia:** La API de consulta del feed debe soportar un peak simultáneo de al menos 4.500 peticiones concurrentes durante los primeros 15 minutos posteriores a una alerta roja sin exceder 500 ms de respuesta. | **OE 4** |
| **RNF03** | **Seguridad** | Confidencialidad y No Repudio | **Cifrado y Biometría:** Cifrado en tránsito mediante TLS 1.3 y en reposo mediante AES-256. El 2.° Botón del Vicerrector exige autenticación biométrica FaceID (LocalAuthentication) con registro de no repudio bajo la Ley N° 21.663. | **OE 1 / OE 3** |
| **RNF04** | **Seguridad** | Protección de la Privacidad | **Privacidad Estudiantil (Ley N° 19.628):** Los reportes fotográficos de estudiantes deben depurar automáticamente los metadatos EXIF del dispositivo y anonimizar la identidad pública del estudiante emisor en el feed comunitario. | **OE 1 / OE 5** |
| **RNF05** | **Usabilidad** | Reconocimiento y Eficiencia | **Regla de los 2 Clics:** La interfaz móvil debe permitir tanto al Administrador de Sede como al Vicerrector completar sus respectivos flujos de determinación y visación en máximo 2 toques de pantalla desde la recepción de la notificación. | **OE 3** |
| **RNF06** | **Fiabilidad** | Disponibilidad y Tolerancia a Fallos | **Disponibilidad 99.5%:** El sistema debe mantenerse operativo durante temporales y eventos críticos. Ante caída de APIs externas de tráfico o clima, debe utilizar el último valor en caché (TTL 10 min) e informar el modo contingencia. | **OE 2** |
| **RNF07** | **Mantenibilidad** | Modularidad y Reusabilidad | **Arquitectura Limpia (Clean Architecture):** El software debe estructurarse mediante capas desacopladas con patrones Adaptador y Observador, facilitando la incorporación de nuevas APIs o sedes sin reescribir la lógica central. | **OE 6** |
| **RNF08** | **Portabilidad** | Adaptabilidad y Compatibilidad | **Compatibilidad Móvil Multiplataforma:** La interfaz cliente debe funcionar sin alteraciones visuales en iOS 16+ y Android 12+, adaptándose a anchos de pantalla desde 375 px (iPhone SE) hasta 430 px (iPhone Pro Max). | **OE 1 / OE 5** |

#### e. Criterios de Aceptación (Formato Gherkin: Dado / Cuando / Entonces)

| Historia | Escenario | Criterio de Aceptación |
|---|---|---|
| **HDU-01** | Identificación automática por usuario de la App de INACAP | **Dado** que un estudiante inicia sesión con su usuario institucional de la App de INACAP perteneciente a Sede Maipú, **Cuando** ingresa a la sección Alerta Sede, **Entonces** el sistema reconoce automáticamente su perfil y su sede sin pedirle digitar nuevamente su RUT, mostrándole las alertas de Sede Maipú. |
| **HDU-02** | Superación de umbral climático en Maipú | **Dado** que el umbral de alerta roja por lluvia en 24h está configurado en 40 mm, **Cuando** la consulta meteorológica de Sede Maipú registra una proyección de 45 mm, **Entonces** el sistema clasifica el riesgo en **Rojo** y genera una recomendación pendiente para el Administrador de Sede. |
| **HDU-03 / HDU-04** | Aprobación directiva y recepción en la App | **Dado** que existe una recomendación pendiente en el panel directivo, **Cuando** el Administrador de Sede pulsa *"Aprobar y Enviar"*, **Entonces** el aviso se publica de inmediato en la bandeja del simulador de la App de INACAP de los estudiantes y docentes de Sede Maipú. |
| **HDU-05** | Subida de foto de calle anegada | **Dado** que un alumno detecta inundación en el paradero de Av. Pajaritos frente a la sede, **Cuando** adjunta una foto y comentario breve desde la App, **Entonces** el sistema comprime la imagen y publica el reporte con fecha y hora. |

#### e.1. Matriz de Trazabilidad Tridimensional de Requerimientos (RTM) (Criterio 1.1.3.9)

La siguiente **Matriz de Trazabilidad de Requerimientos (Requirements Traceability Matrix - RTM)** demuestra la coherencia de ingeniería entre cada Objetivo Específico (OE), Historia de Usuario (HDU), Requerimiento Funcional (RF), Requerimiento No Funcional (RNF bajo ISO 25010) y la Causa Raíz mitigada:

| Código Req. | Tipo | Descripción Sintética | Objetivo Específico | Historia de Usuario | Requerimiento No Funcional Asociado | Causa Raíz Mitigada (5 Porqués) |
|---|---|---|:---:|:---:|---|---|
| **RF01** | Funcional | Identificación Institucional RBAC | **OE 1** | **HDU-01** | RNF03 (Seguridad RBAC) / RNF04 (Privacidad) | Falta de segmentación por sede en canales actuales |
| **RF02** | Funcional | Ingesta Multi-Riesgo (5 Pilares) | **OE 2** | **HDU-02** | RNF06 (Fiabilidad Fallback) / RNF07 (Adaptadores) | Ceguera situacional ante múltiples eventos |
| **RF03** | Funcional | Semáforo de Riesgo Perimetral | **OE 2** | **HDU-02** | RNF05 (Usabilidad Visual) | Carencia de umbrales cuantitativos de decisión |
| **RF04** | Funcional | 1.° Botón Determinación Operativa | **OE 3** | **HDU-03** | RNF05 (Regla de 2 Clics) / RNF03 (Auditoría) | Ausencia de protocolo formal de propuesta |
| **RF05** | Funcional | 2.° Botón Autorización Vicerrector | **OE 3** | **HDU-04** | RNF03 (Biometría FaceID) / RNF05 (No Repudio) | Riesgo de decisiones unilaterales sin respaldo legal |
| **RF06** | Funcional | Notificación Push Masiva (<2s) | **OE 4** | **HDU-05** | RNF01 (Latencia < 2s) / RNF02 (4.500 usuarios) | Avisos tardíos cuando el alumno ya viajó |
| **RF07** | Funcional | Feed Comunitario de Incidentes | **OE 5** | **HDU-06** | RNF08 (Compatibilidad Móvil) | Desconocimiento del estado real del transporte |
| **RF08** | Funcional | Reportes con Foto Geolocalizada | **OE 5** | **HDU-06** | RNF04 (Depuración EXIF) / RNF06 (Compresión) | Dependencia exclusiva de canales tradicionales |
| **RF09** | Funcional | Auditoría Inmutable (Ley 21.663) | **OE 3 / OE 6** | **HDU-07** | RNF03 (SHA-256) / RNF07 (Mantenibilidad) | Falta de bitácora formal ante contingencias |


#### f. Prototipado y Mockups Móviles del Ecosistema Multi-Riesgo y Flujo de Escalamiento (Doble Botón)

Para tangibilizar la interacción de los diferentes perfiles y enriquecer la especificación técnica de las Historias de Usuario (alineado a la hoja `2.Mockup` de la planilla oficial `HDU_Inacap.xlsx`), se diseñaron los prototipos móviles individuales (**un teléfono por vista**) que reflejan el **ADN integral multi-riesgo** y el **Flujo de Escalamiento Completo de Crisis**.

El sistema **Alerta Sede** supera el enfoque meramente meteorológico para consolidar en una sola pantalla los **5 Pilares Críticos de Contingencia Urbana** que impactan directamente el acceso a INACAP Sede Maipú:
1. 🌧️ **Lluvias y Eventos Climáticos:** Monitoreo hiperlocal de precipitaciones (46.5 mm acumulados), rachas de viento y anegamiento en accesos clave (Paso bajo nivel Santa Elena y Segunda Transversal).
2. 📢 **Protestas y Manifestaciones:** Monitoreo de desórdenes y bloqueos de calzada en Av. Los Pajaritos, Estación Metro Santiago Bueras y Plaza de Maipú con interrupción de buses RED.
3. 🚗 **Accidentes de Tránsito:** Detección de colisiones múltiples en ejes neurálgicos (Autopista Américo Vespucio Sur c/ Pajaritos, Camino a Melipilla) que provocan congestión extrema (>45 min).
4. 📰 **Noticias y Avisos Comunales:** Integración de alertas oficiales de Senapred (Alerta Temprana Amarilla), cortes de suministro eléctrico (Enel) o de agua potable comunal (SMAPA).
5. 👥 **Reportes de Alumnos en Terreno (Crowdsourcing):** Estudiantes y docentes reportando en tiempo real con geolocalización y fotografía ("paraderos colapsados", "calles anegadas", "micros que no se detienen"), validando la situación real de viaje.

Bajo este ecosistema, la activación de una suspensión de actividades presenciales en INACAP Sede Maipú exige el cumplimiento estricto del **Principio de Doble Control (*Four-Eyes Principle*)**, donde tanto el Administrador de Sede como el Vicerrector deben presionar sus respectivos botones para despachar la alerta a la comunidad:

```text
[ Radar Multi-Riesgo: 🌧️ Lluvia + 📢 Protestas + 🚗 Accidentes + 📰 Noticias + 👥 Alumnos ]
                                      │
                                      ▼
        1.° BOTÓN (Admin de Sede / Operaciones): Determinación Operativa de Crisis
                                      │
                                      ▼ (Estado: «Pendiente de Visación»)
        2.° BOTÓN (Vicerrector de Sede): Autorización Directiva Institucional (FaceID)
                                      │
                                      ▼
        [ Notificación Push Inmediata (<2s) a 4.120 Alumnos y Docentes en App INACAP ]
```

---

> [!TIP]
> **Simulador Móvil Interactivo para Presentación y Defensa:** Para la defensa del proyecto ante la comisión docente, se construyó el artefacto ejecutable interactivo [`docs/Simulador_App_Movil_Alerta_Sede.html`](Simulador_App_Movil_Alerta_Sede.html), el cual emula un dispositivo iPhone 15 Pro completo en el navegador web, permitiendo alternar en vivo entre las tres vistas (Admin Sede, Vicerrector y Alumno) y ejecutar en tiempo real el 1.° y 2.° botón de escalamiento con simulación de FaceID y despacho push.

![Flujo Completo de Escalamiento Institucional](img/phone_trio_escalamiento.png)

*Figura 0: Vista panorámica del Flujo de Escalamiento de Crisis Alerta Sede. De izquierda a derecha: Paso 1 (Determinación operativa en consola multi-riesgo del Admin de Sede), Paso 2 (Autorización directiva con FaceID en el celular del Vicerrector) y Paso 3 (Recepción de la alerta certificada en menos de 2 segundos en la App de 4.120 alumnos y 182 docentes).*

---

##### 1. Vista Móvil Administrador de Sede: Consola Multi-Riesgo y Determinación Operativa (1.° Botón)

![Vista Administrador de Sede - Consola Multi-Riesgo](img/phone1_admin.png)

*Figura 1: Pantalla móvil del Administrador de Operaciones de Sede Maipú. Visualiza en la cabecera los 5 vectores del ADN del proyecto (🌧️ 46.5 mm, 📢 Protesta en Pajaritos, 🚗 Accidente en Vespucio Sur, 📰 Alerta Senapred, 👥 18 Reportes en vivo de alumnos). Evalúa el colapso perimetral, formula la determinación operativa de suspender clases presenciales y presiona el 1.° Botón obligatorio para elevar la solicitud a Vicerrectoría.*

* **Consola Multi-Riesgo en Tiempo Real:** El Administrador de Sede no solo mira el pluviómetro; contrasta el informe de Senapred, las cámaras de tránsito en Vespucio Sur y las fotos subidas por los estudiantes en paraderos de Av. Pajaritos.
* **1.° Botón Obligatorio:** `[⚡ 1.° BOTÓN: DETERMINAR Y ELEVAR A VICERRECTORÍA]`. La alerta no se despacha a los estudiantes de forma intempestiva; queda en estado formal *"Pendiente de Visación Institucional"*.

---

##### 2. Vista Móvil Vicerrector de Sede: Visación Directiva y Despacho Masivo (2.° Botón)

![Vista Vicerrector de Sede - Modo Dirección](img/phone2_vicerrector.png)

*Figura 2: Pantalla móvil del Vicerrector de Sede Maipú en «Modo Dirección». Recibe el expediente de solicitud #2026-088 elevado por Operaciones, revisa la evidencia consolidada de los 5 pilares, analiza la métrica de afectación (4.120 alumnos y 182 docentes) y ejecuta el 2.° Botón con validación biométrica FaceID para despachar la resolución oficial.*

* **Autoridad Institucional y Trazabilidad:** El Vicerrector evalúa el impacto académico y de seguridad, visando la transición a modalidad online (Teams) conforme a la Ley N° 21.663 de Ciberseguridad y Gestión de Incidentes.
* **2.° Botón Obligatorio:** `[🛡️ 2.° BOTÓN: AUTORIZAR SUSPENSIÓN Y DESPACHAR A TODA LA SEDE]`. Solo al presionar este botón biométrico se gatilla el despacho inmediato de la alerta certificada.

---

##### 3. Vista Móvil Estudiantes y Docentes: Alerta Certificada, Feed Multi-Riesgo y Reportes (Pilar Alumnos)

![Vista Estudiantes y Docentes - Alerta y Feed](img/phone3_student.png)

*Figura 3: Pantalla móvil del Estudiante y Docente en la App oficial de INACAP. Recibe instantáneamente el banner de suspensión con certificación de doble firma (Operaciones + Vicerrectoría). Dispone de un feed en vivo filtrable por los 5 vectores (Lluvia, Protestas, Tránsito, Noticias, Comunidad) y del botón prioritario de reporte ciudadano con cámara fotográfica.*

* **Certidumbre Total con Doble Sello:** El alumno ve claramente que la resolución fue formulada por Operaciones a las 17:36 y autorizada por el Vicerrector a las 17:44, eliminando cualquier confusión o fake news.
* **Feed Comunitario y Reporte Ciudadano (Pilar Alumnos):** El estudiante puede consultar en tiempo real qué ocurre en los paraderos y estaciones de Metro, y utilizar el botón `[📸 REPORTAR CON FOTO]` para advertir a sus pares sobre cortes imprevistos, micros colapsadas o calles anegadas en su trayecto.

---


### 4. Determinación de las metodologías y necesidades de seguridad

#### a. Comparación de Metodologías

| Dimensión | **Kanban (Seleccionada)** | **Scrum** | **Cascada (Waterfall)** |
|---|---|---|---|
| **Flujo de Trabajo** | Flujo continuo visual estructurado estrictamente en las 3 columnas del modelo Kanban estándar: **Por hacer**, **Haciendo** (con límite WIP = 2), y **Terminado**. | Iteraciones cerradas (*Sprints* de 2 a 4 semanas) con eventos fijos. | Secuencial y rígido; no avanza a la siguiente fase hasta cerrar la anterior. |
| **Idoneidad para Plan de 9 Semanas** | **Alta:** Permite controlar semana a semana el avance continuo sin burocracia ni sobrecarga de ceremonias. | **Media:** Exige roles separados (*Product Owner*, *Scrum Master*, *Developers*) que resultan sobrecargados en proyectos individuales. | **Baja:** Poca capacidad de respuesta ante ajustes sobre la marcha. |
| **Control de Calidad / Criterio de Término** | Transición directa a la columna **Terminado** una vez cumplido el 100% de la *Definition of Done* (DoD) y los criterios de aceptación técnicos de cada tarjeta. | Solo al final del Sprint (*Sprint Review*). | Solo al término de la fase de pruebas al final del proyecto. |

#### b. Selección y Justificación de la Metodología + Enfoque de Ingeniería Aumentada

1. **Gestión Visual de Flujo Continuo con Kanban en GitHub:**  
   Se selecciona **Kanban** apoyado en **GitHub Projects & Issues** porque permite gestionar de forma visual y transparente las **9 semanas del proyecto** mediante el tablero estándar de 3 columnas (**Por hacer**, **Haciendo**, **Terminado**): cada actividad del diagnóstico es una tarjeta con su propio checklist técnico y se mueve a **Terminado** una vez completados sus criterios de aceptación, aplicando límites de trabajo en curso (WIP Limits = 2) en la columna **Haciendo** para evitar la sobrecarga de tareas simultáneas.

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

---

## ANEXO 1: BANCO DE PREGUNTAS Y RESPUESTAS PARA LA DEFENSA ORAL ANTE EL DOCENTE (CRITERIO 1.1.5.15)

Para dar cumplimiento con el nivel **Destacado (10 puntos)** en el criterio de evaluación oral de la Unidad 1, se presenta la fundamentación técnica y metodológica de las preguntas críticas que formulará el docente evaluador:

---

### Pregunta 1: ¿Por qué el proyecto Alerta Sede no es simplemente una aplicación meteorológica o de lluvia?
* **Respuesta técnica:** Porque el problema real de los estudiantes y docentes de INACAP Sede Maipú no es la lluvia en sí, sino la **inviabilidad del traslado seguro**. En el contexto urbano de Maipú, el acceso colapsa por una combinación sinérgica de eventos: lluvias intensas que anegan pasos bajo nivel (Santa Elena), protestas que cortan la calzada en Av. Los Pajaritos y Metro Santiago Bueras, colisiones en Vespucio Sur y desvíos de buses RED. Un pluviómetro digital solo mide agua; **Alerta Sede consolida los 5 pilares de contingencia** (Lluvia, Protestas, Accidentes, Noticias oficiales y Reportes de alumnos en terreno) para tomar decisiones operativas fundadas.

---

### Pregunta 2: ¿En qué consiste el Principio de Doble Control (*Four-Eyes Principle*) y por qué es obligatorio en la arquitectura?
* **Respuesta técnica:** Es un principio de ciberseguridad y gobernanza corporativa que estipula que una acción de alto impacto no puede ser ejecutada por un único individuo. 
  * El **Paso 1 (Administrador de Sede / Operaciones)** formula la *Determinación Operativa* en terreno tras evaluar el radar multi-riesgo y ejecuta el 1.° Botón (`[Determinar y Elevar a Vicerrectoría]`). La alerta queda en estado *Pendiente de Visación*.
  * El **Paso 2 (Vicerrector de Sede)** actúa como máxima autoridad formal en «Modo Dirección», evalúa el impacto en los 4.120 alumnos y 182 docentes, y ejecuta el 2.° Botón (`[Autorizar Suspensión y Despachar]`) mediante validación biométrica FaceID.
  * Este diseño elimina el riesgo de suspensiones intempestivas unilaterales, falsas alarmas o pánico colectivo, garantizando la trazabilidad jurídica bajo la Ley N° 21.663.

---

### Pregunta 3: ¿Cómo se calculó y justificó técnicamente la matriz de 108 Horas-Hombre (HH)?
* **Respuesta técnica:** El cálculo se realizó aplicando el modelo de **Ingeniería de Software Aumentada (AI-Augmented Software Engineering)**. La línea base tradicional para un proyecto de esta envergadura exige 168 HH ($2.688.000 CLP). Mediante el uso de herramientas de asistencia sintáctica para la generación de andamiajes de código, generación de suites de prueba QA y documentación estructurada, se obtuvo una eficiencia neta de -60 HH (-35,7%). Las 108 HH netas se distribuyen de forma realista en **12 horas semanales a lo largo de las 9 semanas exactas** del ciclo académico (9 semanas × 12 HH = 108 HH), con un costo directo valorizado de $1.728.000 CLP y un presupuesto total con 10% de contingencia de $2.079.000 CLP.

---

### Pregunta 4: ¿Por qué se seleccionó Kanban y no Scrum para este proyecto?
* **Respuesta técnica:** Por las características del equipo y el plazo del proyecto:
  1. **Dimensión del equipo:** Scrum está diseñado para equipos multidisciplinarios de 3 a 9 personas, requiriendo ceremonias formales que agregan un overhead improductivo para un desarrollador fullstack individual.
  2. **Gestión de flujo continuo:** Kanban gestiona el trabajo mediante límites estrictos de trabajo en progreso (WIP Limits = 2), evitando cuellos de botella y adaptándose de inmediato a los descubrimientos de cada semana.
  3. **Visualización y métricas de flujo:** El tablero Kanban en GitHub Projects permite auditar en tiempo real el *Lead Time* y *Cycle Time* de cada Historia de Usuario, asegurando entregas incrementales sin esperar al cierre de un sprint rígido.

---

### Pregunta 5: ¿Cómo se asegura la privacidad y qué impacto ético tienen los reportes fotográficos de los estudiantes?
* **Respuesta técnica:** Se implementa un protocolo ético basado en el **Código de Ética ACM / IEEE** y la **Ley N° 19.628 sobre Protección de la Vida Privada**:
  * **Anonimización y Limpieza EXIF:** Al subir una fotografía de un paradero o calle anegada, el sistema elimina automáticamente los metadatos de privacidad del dispositivo y aplica difuminado facial a transeúntes.
  * **Moderación y Filtro Anti-Spam:** El reporte no se difunde sin validación algorítmica previa de geolocalización (radio de 1.5 km de la sede) para evitar bromas o imágenes engañosas.
  * **Consentimiento informado:** La App informa explícitamente al alumno que su reporte se comparte exclusivamente con fines de seguridad de la comunidad educativa.

---

### Pregunta 6: ¿Por qué el Vicerrector tiene acceso a una App móvil en lugar de esperar a una plataforma web de escritorio?
* **Respuesta técnica:** Porque las crisis no avisan ni ocurren en horario de oficina. En situaciones de temporal de madrugada o cortes imprevistos en Av. Pajaritos a las 17:30 hrs, el Vicerrector suele encontrarse en tránsito o fuera de su oficina. Una App nativa con perfil «Modo Dirección» le permite recibir la notificación push de Operaciones en su teléfono, verificar la evidencia en 30 segundos y autorizar la suspensión mediante autenticación biométrica (FaceID / huella) con valor probatorio legal.

---

### Pregunta 7: ¿Qué garantiza que la notificación llegue en menos de 2 segundos a los 4.120 estudiantes?
* **Respuesta técnica:** El requerimiento no funcional **RNF01 (Rendimiento)** se sustenta en una arquitectura orientada a eventos (*Event-Driven*) desacoplada con **Firebase Cloud Messaging (FCM)** sobre protocolo HTTP/2 multiplexado. FCM permite el despacho de paquetes push masivos con tiempos de entrega de red inferiores a 1.2 segundos para 5.000 conexiones concurrentes, evitando la sobrecarga de un servidor web monolítico.

---

### Pregunta 8: ¿Cuál es la diferencia entre el Costo del Proyecto y el Presupuesto del Proyecto en este informe?
* **Respuesta técnica:** El **Costo del Proyecto** ($1.890.000 CLP) representa el valor económico real de los recursos consumidos para construir la solución: Recursos Humanos (108 HH a $16.000/HH = $1.728.000), equipamiento computacional depreciado ($90.000) y suministros de red ($72.000). El **Presupuesto del Proyecto** ($2.079.000 CLP) es la asignación financiera total planificada, la cual incorpora una **reserva de contingencia del 10%** ($189.000 CLP) conforme a las mejores prácticas del PMI / PMBOK para absorber riesgos imprevistos durante las 9 semanas.

---

### Pregunta 9: ¿Cómo se alinea el proyecto con la Ley Marco de Ciberseguridad N° 21.663?
* **Respuesta técnica:** La Ley N° 21.663 clasifica los sistemas de gestión de crisis y telecomunicaciones institucionales como servicios esenciales que requieren deberes de notificación de incidentes, trazabilidad y gobernanza de la seguridad. Alerta Sede incorpora:
  * Registro inmutable de auditoría con sellos de tiempo y hashes SHA-256 para cada determinación y autorización.
  * Control de acceso basado en roles (RBAC) con principio de mínimo privilegio.
  * Cifrado en tránsito (TLS 1.3) y en reposo (AES-256) para toda la información perimetral y estudiantil.

---

### Pregunta 10: ¿Qué entregables concretos comprende esta primera etapa (Unidad 1) del Proyecto Integrado?
* **Respuesta técnica:** En estricto cumplimiento con la pauta de la Unidad 1 (*Diagnóstico del Problema Informático*), los entregables son:
  1. El **Informe de Diagnóstico Sumativa 01 (`.docx`)**: Que formaliza los 5 Porqués, el levantamiento de antecedentes, la matriz de 108 HH, la especificación completa de requerimientos (RF y RNF bajo ISO 25010), el prototipado del flujo de doble botón y la justificación metodológica/seguridad.
  2. La **Planilla Oficial de Historias de Usuario (`HDU_Inacap.xlsx`)**: Con las 7 Historias de Usuario priorizadas (MoSCoW), criterios de aceptación Gherkin y el flujo de proceso de crisis.
  * *En esta fase no se entrega código productivo ni despliegues web, sentando las bases analíticas sólidas para la fase de construcción.*
