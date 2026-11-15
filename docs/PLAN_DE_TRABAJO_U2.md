# PLAN DE TRABAJO OFICIAL — UNIDAD 2: DISEÑO DE LA SOLUCIÓN INFORMÁTICA
## Proyecto Integrado (TIHV43) — INACAP Sede Maipú
**Solución:** Alerta Sede  
**Estudiante:** Alexis Patricio Ferrada Pérez  
**Docente Evaluador:** Manuel Esteban Rojas Villarroel  
**Sección:** V-FB50-N4-P14-C1/V Maipú FB5 (Grupo G08)  
**Marco de Referencia:** Modelo de Vistas 4+1 (ISO/IEC/IEEE 42010), Arquitectura de Microservicios, Scrum / Kanban  

---

## 1. OBJETIVO GENERAL Y ALCANCE DE LA UNIDAD 2

Transformar el diagnóstico de requerimientos (Unidad 1) en una **Arquitectura de Software formal de nivel industrial** con estándar de Proyecto de Título, modelando cada una de las 5 vistas del paradigma 4+1 de Kruchten, diseñando la base de datos relacional normalizada y estableciendo la estrategia de ciberseguridad y pruebas.

---

## 2. ESTRUCTURA DE FASES Y CRONOGRAMA DE ENTREGABLES

```mermaid
flowchart TD
    subgraph FASE_1 ["Fase 1: Preparación y Alineación (Semana 1)"]
        F1_A["1.1 Revisión Guía y Rúbrica U2 de Ambiente de Aprendizaje"]
        F1_B["1.2 Configuración del Tablero Kanban U2 (Por hacer, Haciendo, Terminado)"]
        F1_C["1.3 Refinamiento de Épicas e Historias de Usuario (INVEST/DEEP)"]
    end

    subgraph FASE_2 ["Fase 2: Vista de Escenarios +1 y Dominio Lógico (Semana 2)"]
        F2_A["2.1 Documentación Detallada de Casos de Uso Nivel 0 (CU-01 a CU-06)"]
        F2_B["2.2 Diagrama de Clases UML del Dominio"]
        F2_C["2.3 Diagramas de Secuencia UML (Navegación y Doble Botón)"]
    end

    subgraph FASE_3 ["Fase 3: Arquitectura Microservicios y Procesos BPMN (Semana 3)"]
        F3_A["3.1 Vista de Desarrollo: Diagrama de Componentes de Microservicios"]
        F3_B["3.2 Vista de Procesos: Diagrama BPMN 2.0 (Flujo 4-Ojos Operaciones/Dirección)"]
        F3_C["3.3 Vista Física: Diagrama de Despliegue (Edge, Cloudflare, Supabase, FCM)"]
    end

    subgraph FASE_4 ["Fase 4: Base de Datos Relacional y UI/UX (Semana 4)"]
        F4_A["4.1 Modelo Entidad-Relación y Normalización 1FN, 2FN, 3FN"]
        F4_B["4.2 Script DDL PostgreSQL con Índices B-Tree (Optimizado < 200ms)"]
        F4_C["4.3 Mapa del Sitio y Modelo de Navegación HDGM/OOHDM"]
        F4_D["4.4 Prototipo Wireframes a Mockups de Alta Fidelidad"]
    end

    subgraph FASE_5 ["Fase 5: Ciberseguridad, Calidad y Compilación Final (Semana 5)"]
        F5_A["5.1 Matriz de Mitigación OWASP Top 10 y Ley 21.663"]
        F5_B["5.2 Matriz de Pruebas de Software (Caja Blanca y Caja Negra)"]
        F5_C["5.3 Compilación del Informe Word (.docx) bajo Formato Oficial INACAP"]
        F5_D["5.4 Empaquetado Final de Entrega y Push Definitivo a GitHub"]
    end

    FASE_1 --> FASE_2
    FASE_2 --> FASE_3
    FASE_3 --> FASE_4
    FASE_4 --> FASE_5
```

---

## 3. MATRIZ DETALLADA DE ACTIVIDADES Y CRITERIOS DE ACEPTACIÓN

| Fase | Hito / Actividad | Entregable Técnico | Criterio de Aceptación (Exigencia Profe Rojas) |
| :--- | :--- | :--- | :--- |
| **Fase 1** | **Alineación y Backlog** | `docs/HDU_Inacap.xlsx` y Tablero GitHub | • Tablero con 3 columnas estrictas (`Por hacer`, `Haciendo`, `Terminado`).<br>• Sin profesor como validador operativo.<br>• Historias priorizadas con MoSCoW y puntos Fibonacci. |
| **Fase 2** | **Vista de Escenarios (+1)** | Sección 3 de Informe U2 | • Casos de Uso Nivel 0 con plantilla oficial:<br>  - Actor, Pre/Postcondición, Flujo Principal numerado (Actor vs Sistema), Alternativos (`<<extend>>`) y Excepciones.<br>• Trazabilidad directa a RF y HDU. |
| **Fase 2** | **Vista Lógica** | Sección 4 de Informe U2 | • Diagrama de Clases UML con multiplicidad, tipos y visibilidad.<br>• Diagrama de Secuencia de navegación y disparo de alertas. |
| **Fase 3** | **Vista de Componentes (Microservicios)** | Sección 5 de Informe U2 | • Microservicios desacoplados: Ingesta/Scraping, Escalamiento 4-Ojos, Push FCM, Reportes Ciudadanos.<br>• Justificación de tolerancia a fallos. |
| **Fase 3** | **Vista de Procesos (BPMN 2.0)** | Sección 6 de Informe U2 | • Carriles separados para Operaciones (Patricio Gómez), Vicerrectoría y Sistema.<br>• Compuerta exclusiva del Doble Botón validando no-autoaprobación. |
| **Fase 3** | **Vista Física / Despliegue** | Sección 7 de Informe U2 | • Topología perimetral (Edge WAF, Cloudflare Workers, PostgreSQL Serverless, FCM, Clientes PWA). |
| **Fase 4** | **Base de Datos Relacional** | Sección 8 de Informe U2 + Script `.sql` | • MER normalizado en 3FN.<br>• DDL con PK UUID, FK y restricciones de integridad.<br>• Índices B-Tree con garantía de resolución en `< 200 ms`. |
| **Fase 4** | **UI/UX y Navegación** | Sección 9 de Informe U2 + Prototipo HTML | • Árbol jerárquico HDGM/OOHDM con máximo 2 clics a funciones críticas.<br>• Wireframes ➔ Mockups interactivos de la app y panel admin. |
| **Fase 5** | **Seguridad y Pruebas (ISO 25010)** | Sección 10 de Informe U2 | • Mitigación explícita de vulnerabilidades OWASP Top 10.<br>• Cumplimiento de Ley 21.663.<br>• KPI de latencia de notificación push masiva `< 2.0 s` a 4.302 alumnos.<br>• Casos de prueba de Caja Blanca y Caja Negra. |
| **Fase 5** | **Entrega Final Sumativa** | Documento `.docx` oficial + ZIP final | • Documento Word perfectamente formateado según plantilla institucional.<br>• Cero saltos de página huérfanos, numeración coherente. |

---

## 4. ROL DE LAS HERRAMIENTAS Y ENTORNO DE TRABAJO

* **Plataforma Principal:** Mac (entorno actual con Git, Node, Python y Antigravity sincronizado).
* **Control de Versiones y Gestión:** GitHub (`https://github.com/alexispferrada-wq/alerta-sede`) con ramas, commits estructurados (`feat:`, `docs:`, `fix:`) y GitHub Projects en 3 columnas.
* **Modelado y Diagramación:** Mermaid renderizable en Markdown + exportación a SVG/PNG de alta resolución para el informe Word.
* **Generación Documental:** Script automatizado en Python (`python-docx`) para inyectar contenido sin romper estilos institucionales.

---

## 5. ACCIONES INMEDIATAS A LA ESPERA DEL MATERIAL DEL AMBIENTE

1. **Recepción del Material:** Apenas descargues del Ambiente de Aprendizaje:
   * La **Guía de Aprendizaje Unidad 2 (ABPRO U2)**.
   * La **Rúbrica de Evaluación de la Sumativa 2**.
   * La **Plantilla o Formato propuesto Word de la Sumativa 2**.
2. **Cotejo y Ajuste Fino:**
   * Compararemos la rúbrica oficial de INACAP con el informe maestro ya redactado (`docs/INFORME_DISENO_U2_ALERTA_SEDE.md`) para verificar que cada criterio de puntaje máximo quede cubierto al 100%.
   * Ajustaremos títulos o numeraciones si la plantilla Word de U2 trae secciones particulares.
