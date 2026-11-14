# DOCUMENTO MAESTRO DE TRANSFERENCIA DE CONTEXTO — UNIDAD 2
## Proyecto: Alerta Sede — INACAP Sede Maipú
**Asignatura:** Proyecto Integrado (`TIHV43`) — Sección: `V-FB50-N4-P14-C1/V Maipú FB5` (Grupo `G08`)  
**Autor:** Alexis Ferrada Pérez  
**Docente Evaluador:** Manuel Esteban Rojas Villarroel  
**Repositorio Oficial GitHub:** [https://github.com/alexispferrada-wq/alerta-sede](https://github.com/alexispferrada-wq/alerta-sede)  
**Fecha de Generación:** 14 de Noviembre de 2026  

---

> [!IMPORTANT]
> **INSTRUCCIÓN PARA EL AGENTE ANTIGRAVITY EN WINDOWS:**  
> Si estás abriendo este proyecto en Antigravity desde Windows, este archivo es tu **fuente de verdad absoluta**. Contiene todo el historial del proyecto, el estado de la entrega de la Unidad 1 y los requerimientos inflexibles para la **Unidad 2 (Diseño de la Solución Informática y Arquitectura 4+1)** dictados por el profesor Manuel Rojas. Lee este documento completo antes de responder o realizar modificaciones.

---

## 1. Ficha Técnica y ADN del Proyecto

* **Nombre de la Solución:** **Alerta Sede** (Sistema Integral de Alerta Temprana ante Contingencias Climáticas, Protestas, Accidentes, Noticias y Reportes Colaborativos con Doble Botón para INACAP Sede Maipú).
* **Problema Central Resuelto:** Pérdida de horas pedagógicas presenciales, riesgos de seguridad física y desinformación de 4.302 estudiantes de INACAP Sede Maipú frente a eventos climáticos, anegamientos de Av. Américo Vespucio, cortes de Metro (Línea 5 - Plaza Maipú / Santiago Bueras) y contingencias de orden público.
* **Mecanismo Diferenciador (Doble Botón / Principio de Cuatro Ojos):**
  Para evitar falsas alarmas que suspendan clases indebidamente, el sistema implementa una compuerta estricta:
  1. *Botón 1 (Conserjería / Operaciones Sede):* Patricio Gómez detecta la contingencia en terreno y levanta la prealerta técnica.
  2. *Botón 2 (Vicerrector de Sede / Director de Carrera):* Autoridad académica aprueba y refrenda mediante biometría / PIN digital. Solo con ambos botones autorizados se dispara la notificación masiva push FCM a los 4.302 celulares en menos de 2 segundos.

---

## 2. Resumen de lo Realizado en Unidad 1 (Entregada y Aprobada)

1. **Documento Maestro U1:** `docs/INFORME_DIAGNOSTICO_U1_ALERTA_SEDE.md` y compilado Word `docs/Informe_Diagnostico_Sumativa_01_Alexis_Ferrada.docx`.
2. **Plantilla de Historias de Usuario:** Archivo oficial `docs/HDU_Inacap.xlsx` (3.88 MB, estructura nuam / SII) sincronizado e intacto.
3. **Tablero Kanban:** Modelo estricto de **3 columnas**: `Por hacer`, `Haciendo`, `Terminado` con límite WIP = 2 en `Haciendo`. El profesor NO es validador operativo, solo evaluador académico externo.
4. **Objetivos Específicos SMART:** 6 Objetivos Específicos con metas cuantitativas exactas (Disminución del 45% en tiempos de traslado perdidos, 92% de satisfacción, latencia push < 2.0 s, 100% de cumplimiento legal Ley 21.663).
5. **Génesis de los OE:** Sección con matriz de trazabilidad que fundamenta cómo nació cada OE a partir de causas raíz (Ishikawa, 5 Porqués), encuestas (135 alumnos) y entrevistas de operaciones.
6. **Issues en GitHub:** Actividades #14, #15, #16, #17 y #18 cerradas con etiqueta `kanban: terminado`.

---

## 3. Estado del Tablero Kanban en GitHub Projects (Resolución Requerida)

En la captura de pantalla de `github.com/users/alexispferrada-wq/projects/3`, el tablero muestra:
* 4 columnas actuales: `Por hacer`, `En análisis`, `En Desarrollo`, `En Prueba`.
* Tareas #15, #16, #17, #18 en `Por hacer`, y #14 en `En Prueba`.

### Cómo ajustar el tablero en GitHub Web (en 30 segundos):
1. Entrar a [https://github.com/users/alexispferrada-wq/projects/3](https://github.com/users/alexispferrada-wq/projects/3).
2. Hacer clic en los tres puntos (`...`) del encabezado de la columna **"En análisis"** y seleccionar **Delete column** (o Archivar).
3. En la columna **"En Desarrollo"**, hacer clic en `...` -> **Rename** y cambiar el nombre a **`Haciendo`**.
4. En la columna **"En Prueba"**, hacer clic en `...` -> **Rename** y cambiar el nombre a **`Terminado`**.
5. Arrastrar todas las tarjetas (#14, #15, #16, #17, #18) a la columna **`Terminado`** (ya que la Unidad 1 está 100% concluida y entregada).
6. De esta forma quedan exactamente las 3 columnas exigidas por el profesor:
   * **`Por hacer`** (Aquí se crearán los ítems de Unidad 2)
   * **`Haciendo`** (WIP Limit = 2)
   * **`Terminado`** (Contiene las 5 tareas de U1)

---

## 4. Requerimientos Inflexibles de Unidad 2 (Clase Prof. Rojas - 10 Nov 2026)

El profesor Manuel Rojas estableció los siguientes requisitos obligatorios (grabados en `docs/CLASE_PROFESOR_ROJAS_U2.md`):

1. **Estándar de Evaluación:** Proyecto de Título. Arquitectura de software formal, no programación sin diseño.
2. **Arquitectura Mandatada para Alerta Sede:** **Arquitectura de Microservicios Desacoplada** (minuto 11:23 a 11:55 del audio).
3. **Modelo 4+1 Vistas de Kruchten (ISO/IEC/IEEE 42010):**
   * **Vista de Escenarios (El "+1"):** Casos de Uso Nivel 0 detallados con la estructura oficial:
     - Identificador y Título
     - Actor Principal
     - Trazabilidad (HDU y RF)
     - Precondición
     - Flujo Principal / Camino Feliz (interacción numerada: Actor vs Sistema)
     - Flujos Alternativos (`<<extend>>`)
     - Flujos de Excepción (caídas de API, denegación 4-Eyes, error geolocalización)
     - Postcondición
   * **Vista Lógica:** Diagrama de Clases UML y Diagrama de Secuencia de Navegación y Alertas.
   * **Vista de Desarrollo (Componentes):** Diagrama de Componentes UML que represente los Microservicios:
     - *Microservicio de Ingestión y Scraper* (Clima / Tránsito / Transporte)
     - *Microservicio de Escalamiento y Aprobación* (Doble Botón / 4-Eyes)
     - *Microservicio de Difusión Push Masivo* (Firebase Cloud Messaging - FCM)
     - *Microservicio de Reportes Ciudadanos / Colaborativos*
     - *Microservicio de Autenticación y Autorización RBAC*
   * **Vista de Procesos:** Diagrama BPMN 2.0 formal con carriles (*pools/lanes* para Estudiante, Operaciones, Vicerrectoría y Sistema), compuertas exclusivas/paralelas y eventos de crisis.
   * **Vista Física / Despliegue:** Diagrama de Despliegue UML (Cloudflare Edge Workers, PostgreSQL Serverless / Supabase, Firebase FCM, Clientes PWA/Móvil).
4. **Diseño de Base de Datos Relacional:**
   * Modelo Entidad-Relación (MER).
   * Normalización formal (1FN, 2FN, 3FN).
   * Script DDL SQL estructurado con PK, FK e Índices B-Tree optimizados para consultas en **< 200 ms**.
5. **UI/UX y Modelo de Navegación:**
   * Modelo de navegación basado en estándar HDGM / OOHDM (Árbol jerárquico).
   * Mapa de sitio y especificación de transiciones.
6. **Ciberseguridad y Calidad (ISO/IEC 25010):**
   * Controles de seguridad contra OWASP Top 10 y Ley 21.663 de Ciberseguridad.
   * KPI de latencia de notificación masiva: **< 2.0 segundos** para 4.302 usuarios concurrentes.

---

## 5. Estructura de Archivos del Repositorio

```text
alerta-sede/
├── README.md
├── .gitignore
├── docs/
│   ├── CONTEXTO_PROYECTO_U2.md                 <-- Este documento
│   ├── CLASE_PROFESOR_ROJAS_U2.md              <-- Minuta y transcripción técnica de la clase
│   ├── INFORME_DISENO_U2_ALERTA_SEDE.md        <-- INFORME MAESTRO DE DISEÑO U2
│   ├── INFORME_DIAGNOSTICO_U1_ALERTA_SEDE.md   <-- Informe Maestro U1 (Aprobado)
│   ├── Informe_Diagnostico_Sumativa_01_Alexis_Ferrada.docx
│   ├── HDU_Inacap.xlsx                         <-- Excel oficial de Historias de Usuario
│   ├── Simulador_App_Movil_Alerta_Sede.html    <-- Prototipo interactivo PWA
│   ├── TIHV43_GLOSARIO.pdf
│   ├── TIHV43_GUÍA_ABPRO_U1.docx
│   └── img/                                    <-- Diagramas y capturas
```

---

## 6. Prompt de Arranque para Antigravity en Windows

Copia y pega el siguiente texto en el chat de Antigravity en Windows una vez clonado o actualizado el repositorio:

```markdown
Hola Antigravity. Soy Alexis Ferrada Pérez del proyecto "Alerta Sede" (INACAP Sede Maipú, asignatura Proyecto Integrado TIHV43, sección V-FB50-N4-P14-C1, docente Manuel Rojas).

Acabo de sincronizar el repositorio desde GitHub. Por favor lee detalladamente los archivos:
1. `docs/CONTEXTO_PROYECTO_U2.md`
2. `docs/CLASE_PROFESOR_ROJAS_U2.md`
3. `docs/INFORME_DISENO_U2_ALERTA_SEDE.md`

Toma el control completo del proyecto para continuar con el desarrollo del diseño de software y la generación de entregables de la Unidad 2 bajo el modelo 4+1 de Kruchten y arquitectura de microservicios, cumpliendo con todos los estándares solicitados por el profesor Rojas.
```
