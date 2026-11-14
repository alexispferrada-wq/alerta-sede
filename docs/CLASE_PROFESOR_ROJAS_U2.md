# Minuta Técnica y Transcripción Analizada: Clase Profesor Manuel Esteban Rojas Villarroel
**Asignatura:** Proyecto Integrado (`TIHV43`) — INACAP Sede Maipú  
**Fecha de la Clase:** Martes 10 de Noviembre de 2026  
**Duración del Audio:** 32 minutos y 46 segundos  
**Tema:** Kick-off y Directrices Obligatorias de la **Unidad 2: Diseño de la Solución Informática (Arquitectura de Software y Modelo 4+1)**

---

## 1. Declaración Clave del Docente
* **Nivel de Exigencia:** El profesor enfatizó que la evaluación de la Unidad 2 se realiza con **estándar de Proyecto de Título** (minuto 10:00). No se evaluará código artesanal sin arquitectura; se exige ingeniería de software formal bajo estándares internacionales.
* **Respuesta directa al proyecto Alerta Sede (Minuto 11:23 - 11:55):**  
  Ante la consulta de Alexis sobre la emulación de la app móvil y la integración sin usuario tradicional de entrada, el profesor dictaminó:  
  > *«Tiene que tener una arquitectura. Tiene que ser de microservicios, lo más probable... Le crea una arquitectura por lo menos para probarlo.»*  
  **Decisión tomada:** Alerta Sede adopta formalmente una **Arquitectura de Microservicios Desacoplada**.

---

## 2. Los Pilares de la Unidad 2 Exigidos por el Profesor

### Pilar 1: Gestión Ágil y Planificación (Scrum / Kanban / Jira)
* **Ceremonias Scrum:** Manejo formal de las 4 reuniones:
  1. *Sprint Planning* (Planificación del Sprint).
  2. *Daily Scrum* (Reunión diaria de sincronización).
  3. *Sprint Review* (Revisión de incrementos con demostración funcional).
  4. *Sprint Retrospective* (Retrospectiva de mejora continua del equipo).
* **Calidad del Backlog (Acrónimo DEEP):**
  * **D**etailed appropriately (Detallado adecuadamente según prioridad).
  * **E**stimated (Estimado en puntos de historia mediante Planning Poker o Fibonacci).
  * **E**mergent (Emergente y adaptable).
  * **P**rioritized (Priorizado mediante MoSCoW / Valor de Negocio).
* **Historias de Usuario (Criterios INVEST):**
  * *Independent* (Independiente), *Negotiable* (Negociable), *Valuable* (Aporta valor), *Estimable* (Estimable en esfuerzo), *Small* (Agotada a un sprint), *Testable* (Verificable con criterios Gherkin).

---

### Pilar 2: Paradigma de Vistas de Arquitectura 4+1 (ISO/IEC/IEEE 42010)
El profesor exige estructurar el diseño de software bajo las 5 vistas del modelo de Philippe Kruchten:

1. **Vista de Escenarios (El "+1" - Núcleo Central):**
   * Es el puente entre el negocio y la ingeniería.
   * Se compone de los **Casos de Uso de Alto Nivel (Nivel 0)** completamente documentados.
2. **Vista Lógica:**
   * **Diagrama de Clases UML:** Entidades, métodos, atributos y relaciones (asociación, agregación, composición, herencia).
   * **Diagrama de Secuencia UML:** Modelamiento de la interacción temporal entre componentes para la navegación y ejecución de peticiones.
3. **Vista de Desarrollo (Componentes):**
   * **Diagrama de Componentes UML:** Representación de la **Arquitectura de Microservicios** (Microservicio Clima/Tránsito, Microservicio Escalamiento/Doble Botón, Microservicio Push FCM, Microservicio Reportes Colaborativos).
4. **Vista de Procesos:**
   * **Diagrama BPMN 2.0 (Business Process Model and Notation):** Flujo de actividades con carriles (*pools* y *lanes*), compuertas exclusivas/paralelas y eventos de crisis (Alerta Sede).
5. **Vista Física / Despliegue:**
   * **Diagrama de Despliegue UML:** Nodos de infraestructura, protocolos (HTTPS / TLS 1.3, WebSockets, WSS), Cloudflare Edge, base de datos y clientes móviles.

---

### Pilar 3: Estructura Obligatoria de Casos de Uso (Nivel 0)
El profesor demostró en vivo cómo documentar cada caso de uso:
1. **Identificador y Título:** Verbo en infinitivo + objeto (ej: *Gestionar Alerta Temprana*).
2. **Actor Principal:** Rol autenticado (ej: *Administrador de Operaciones*, *Vicerrector*, *Estudiante*).
3. **Trazabilidad:** Asociación directa a la Historia de Usuario (HDU) y Requerimiento Funcional (RF).
4. **Precondición:** Condiciones de estado que deben cumplirse antes de ejecutar.
5. **Flujo Principal / Camino Feliz:** Interacción paso a paso numerada:
   * Actor: Ejecuta acción en interfaz.
   * Sistema: Valida reglas de negocio, procesa y responde.
6. **Flujos Alternativos (`<<extend>>`):** Acciones válidas secundarias (ej: limpiar filtros, cambiar coordenadas, ver detalle).
7. **Flujos de Excepción:** Comportamiento ante fallos (ej: API meteorológica no responde, coordenadas fuera de radio Maipú, autenticación biométrica fallida).
8. **Postcondición:** Estado en que queda el sistema tras la ejecución exitosa o fallida.

---

### Pilar 4: Diseño de Interfaz UI/UX y Modelo de Navegación
* **Progresión:** De la Vista de Escenarios ➔ Wireframes de baja fidelidad ➔ Mockups de alta fidelidad.
* **Modelo de Navegación:** Definir la topología de navegación web/móvil (Árbol jerárquico, Estrella o Red) según estándares HDGM / OOHDM.

---

### Pilar 5: Modelamiento de Base de Datos
* **Base de Datos Relacional:** Modelo Entidad-Relación (MER), Normalización (1FN, 2FN, 3FN), Diccionario de Datos y DDL SQL (Tablas, Claves Primarias y Foráneas, Índices B-Tree).

---

### Pilar 6: Ciberseguridad, Calidad y Pruebas
* **Ciberseguridad:** Controles frente a **OWASP Top 10** (Inyecciones, Autenticación Rota, Exposición de Datos, Validación de Entradas, Cifrado AES-256 / TLS 1.3).
* **Calidad de Software e Indicadores (ISO/IEC 25010):**
  * *KPI de Rendimiento en BD:* Consultas procesadas en **< 200 ms**.
  * *KPI de Latencia Push Masivo:* Despacho masivo a 4.302 usuarios en **< 2.0 segundos**.
* **Estrategia de Pruebas:**
  * Pruebas de Caja Blanca (cobertura lógica y valores límite).
  * Pruebas de Caja Negra (entradas vs salidas esperadas).
  * Herramientas de soporte: SonarQube, OWASP ZAP, JUnit / Jest, Enterprise Architect.
