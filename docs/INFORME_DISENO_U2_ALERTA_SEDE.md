# INFORME TÉCNICO DE DISEÑO DE ARQUITECTURA DE SOFTWARE
## UNIDAD 2: ESPECIFICACIÓN Y MODELADO BAJO EL PARADIGMA 4+1 (ISO/IEC/IEEE 42010)

```
================================================================================
INSTITUCIÓN:           INACAP SEDE MAIPÚ
CARRERA:               INGENIERÍA EN INFORMÁTICA
ASIGNATURA:            PROYECTO INTEGRADO (TIHV43)
SECCIÓN:               V-FB50-N4-P14-C1/V Maipú FB5 (Grupo G08)
TÍTULO DEL PROYECTO:   ALERTA SEDE — SISTEMA INTEGRAL DE ALERTA TEMPRANA
                       ANTE CONTINGENCIAS Y REPORTES COLABORATIVOS CON DOBLE BOTÓN
AUTOR:                 ALEXIS PATRICIO FERRADA PÉREZ
DOCENTE EVALUADOR:     MANUEL ESTEBAN ROJAS VILLARROEL
FECHA DE ENTREGA:      NOVIEMBRE DE 2026
VERSIÓN DEL DOCUMENTO: 2.0 (ARQUITECTURA DE MICROSERVICIOS)
================================================================================
```

---

## 1. INTRODUCCIÓN Y ALCANCE DEL DISEÑO

El presente informe constituye el documento maestro de ingeniería de software para la **Unidad 2** del proyecto **Alerta Sede**, enfocado en la transición desde los requerimientos de diagnóstico (Unidad 1) hacia la arquitectura de software de nivel industrial.

En estricta conformidad con las directrices impartidas por el docente evaluador, Don Manuel Esteban Rojas Villarroel, este diseño se formula con el estándar de un **Proyecto de Título**, adoptando formalmente una **Arquitectura de Microservicios Desacoplada** modelada bajo el **Paradigma de las 4+1 Vistas de Philippe Kruchten (ISO/IEC/IEEE 42010)**.

### 1.1. Objetivos del Diseño de Arquitectura
1. **Modelar los Escenarios Críticos (+1):** Documentar los Casos de Uso de Nivel 0 con especificación tabular rigurosa, garantizando trazabilidad absoluta hacia las Historias de Usuario (HDU) y Requerimientos Funcionales (RF).
2. **Estructurar la Vista Lógica:** Definir el modelo de clases de dominio orientado a objetos y la interacción temporal mediante diagramas de secuencia.
3. **Diseñar la Vista de Componentes (Desarrollo):** Organizar la solución en microservicios independientes, desacoplados y contenerizables para ingesta, escalamiento, difusión push y reportes comunitarios.
4. **Formalizar la Vista de Procesos (BPMN 2.0):** Modelar el flujo de decisiones del mecanismo de **Doble Botón (Principio de Cuatro Ojos)** mediante carriles operativos y directivos.
5. **Especificar la Vista Física y Despliegue:** Detallar los nodos de computación perimetral (Edge Computing), bases de datos y canales de mensajería masiva en tiempo real.
6. **Definir el Modelo Relacional y Calidad:** Establecer el esquema relacional normalizado (1FN-3FN) en PostgreSQL con DDL indexado para respuestas `< 200 ms`, mitigando riesgos del OWASP Top 10 y cumpliendo la Ley N° 21.663 de Ciberseguridad.

---

## 2. GESTIÓN ÁGIL DEL PROYECTO (SCRUM / KANBAN)

### 2.1. Adaptación del Backlog Bajo Criterios DEEP e INVEST
El catálogo de historias de usuario del proyecto (`docs/HDU_Inacap.xlsx`) ha sido revalidado asegurando que cada ítem cumpla:
* **INVEST:**
  * **I**ndependientes: Cada microservicio puede probarse y evolucionar sin bloquear a otros.
  * **N**egociables: La interfaz móvil y las fuentes de scrapers son ajustables según el feedback de la comunidad estudiantil.
  * **V**aliosas: Resuelven la pérdida de hasta 4 horas de clases por contingencia vial o climática.
  * **E**stimables: Dimensionadas en la escala Fibonacci (1, 2, 3, 5, 8).
  * **S**mall: Acotadas a iteraciones de sprint de 2 semanas.
  * **T**esteables: Con criterios de aceptación definidos en formato Gherkin (Dado/Cuando/Entonces).
* **DEEP:**
  * **D**etailed appropriately: Las épicas prioritarias (Doble Botón y Push FCM) se encuentran desglosadas a nivel de Caso de Uso y DDL.
  * **E**stimated: Esfuerzo global del proyecto estimado en 89 Story Points.
  * **E**mergent: Capacidad de incorporar nuevos sensores meteorológicos o APIs de transporte público (Red Movilidad).
  * **P**rioritized: Ordenadas según la matriz MoSCoW (Must, Should, Could, Won't).

### 2.2. Modelo de Tablero Kanban de 3 Columnas
En alineación con la directriz del docente evaluador, se establece un tablero Kanban depurado de exactamente **3 columnas operativas**, suprimiendo roles de validación docente en el flujo interno de trabajo:

```mermaid
kanban
  column Por hacer [Por hacer]
    task-u2-01["[U2-P1] Especificación Casos de Uso Nivel 0"]
    task-u2-02["[U2-P2] Diagramación UML 4+1 (Clases, Secuencia, Componentes)"]
    task-u2-03["[U2-P3] Modelado BPMN 2.0 (Flujo Doble Botón)"]
    task-u2-04["[U2-P4] DDL PostgreSQL y Normalización 3FN"]
  column Haciendo [Haciendo (WIP: 2)]
    task-u2-05["[U2-P5] Arquitectura Microservicios Edge"]
    task-u2-06["[U2-P6] Modelo de Navegación HDGM/OOHDM"]
  column Terminado [Terminado]
    task-u1-14["#14 Problemática y Árbol de Problemas U1"]
    task-u1-15["#15 Antecedentes y Justificación U1"]
    task-u1-16["#16 Planificación Levantamiento y Encuestas U1"]
    task-u1-17["#17 Especificación RF, RNF, HDU y Priorización U1"]
    task-u1-18["#18 Metodologías TI, Ley 21.663 y Ética U1"]
```

---

## 3. VISTA DE ESCENARIOS (EL "+1" DE KRUCHTEN - ISO/IEC/IEEE 42010)

La Vista de Escenarios constituye el núcleo arquitectónico que guía todas las demás vistas técnicas. Se detallan a continuación los 6 Casos de Uso de Nivel 0 más representativos de la solución.

### 3.1. Caso de Uso CU-01: Ingestión Automatizada de Contingencias Externas
* **Identificador:** `CU-01`
* **Nombre:** Ingestar y Analizar Datos de Contingencia Externa (Clima / Tránsito / Transporte).
* **Actor Principal:** Sistema Externo / Cron Daemon (Servicio Automatizado).
* **Trazabilidad:** HDU-01, HDU-02 | RF-01, RF-02.
* **Precondición:** APIs de DMC (Dirección Meteorológica de Chile), Red Movilidad y Metro de Santiago operativas y con conectividad de red activa.
* **Flujo Principal (Camino Feliz):**
  1. El microservicio de ingesta despierta en ciclo periódico cada 180 segundos.
  2. El sistema envía peticiones HTTP GET autenticadas a los endpoints meteorológicos y de tráfico con bounding box geográfico de Maipú.
  3. El sistema recibe el payload JSON con métricas de precipitación (mm/h), velocidad de viento (km/h) y estado operativo de estaciones de Metro (Plaza Maipú, Santiago Bueras, Monte Tabor).
  4. El sistema evalúa las reglas de negocio de umbral crítico:
     * Si lluvia acumulada prevista > 15 mm en 3 horas, O
     * Si estación de Metro Plaza Maipú se encuentra cerrada o con acceso restringido.
  5. El sistema clasifica la severidad como **ALERTA AMARILLA** o **ALERTA ROJA**.
  6. El sistema crea un registro en estado `PRE_ALERTA_TECNICA` en la base de datos relacional.
  7. El sistema despacha un evento interno vía Webhook al panel de Operaciones de Sede Maipú.
* **Flujos Alternativos (`<<extend>>`):**
  * *1a. Disparo de Webhook por evento push urgente:* Si el feed de Twitter/X o API de Metro emite un corte imprevisto, se salta el ciclo del cron y se procesa inmediatamente.
* **Flujos de Excepción:**
  * *E1. Timeout o Caída de la API Externa:* Si el servicio meteorológico responde HTTP 500 o timeout > 5000 ms, el sistema reintenta 3 veces con retroceso exponencial (*exponential backoff*). Al fallar, registra en log y degrada el servicio a la última lectura válida en caché Redis.
* **Postcondición:** Prealerta técnica persistida en BD lista para revisión del personal de operaciones de la sede.

---

### 3.2. Caso de Uso CU-02: Generación de Prealerta por Operaciones Sede (Botón 1)
* **Identificador:** `CU-02`
* **Nombre:** Generar Prealerta Técnica Institucional (Activación de Primer Botón).
* **Actor Principal:** Encargado de Operaciones / Prevencionista de Sede (Patricio Gómez).
* **Trazabilidad:** HDU-03 | RF-03, RF-04.
* **Precondición:** Usuario autenticado en el portal web administrativo con rol `OPERACIONES_SEDE` y sesión JWT activa.
* **Flujo Principal (Camino Feliz):**
  1. El Encargado de Operaciones accede a la consola de monitoreo de Alerta Sede.
  2. El sistema despliega la lista de alertas técnicas ingestadas y el mapa de calor de reportes en un radio de 3 km alrededor del campus INACAP Maipú (Av. Américo Vespucio 974).
  3. El Encargado selecciona la contingencia identificada (ej: anegamiento severo en Vespucio con Santa Elena) y pulsa **"Generar Prealerta de Sede"**.
  4. El sistema presenta un formulario con: Tipo de Incidente, Nivel de Impacto Pedagógico, Radio de Afectación y Recomendación Inicial (ej: "Flexibilidad horaria en jornada vespertina").
  5. El Encargado valida la información técnica, adjunta evidencia fotográfica y pulsa **"Activar Botón 1: Firmar y Escalar"**.
  6. El sistema valida los permisos RBAC, estampa firma criptográfica SHA-256 del usuario y cambia el estado de la alerta a `PENDIENTE_VISACION_DIRECTIVA`.
  7. El sistema dispara una notificación de alta prioridad (Push de emergencia y SMS token) al terminal móvil del Vicerrector de Sede y Directores Académicos.
* **Flujos Alternativos (`<<extend>>`):**
  * *4a. Creación de Incidente Manual:* Si la contingencia es un corte no reportado en APIs (ej: fuga de gas en calle adyacente), el Encargado ingresa las coordenadas y descripción desde cero.
* **Flujos de Excepción:**
  * *E1. Intento de publicación directa no autorizada:* Si el operador intenta emitir la notificación masiva a los alumnos sin visación directiva, el sistema bloquea la acción arrojando error `403 Forbidden: Requiere refrendo del Principio de Cuatro Ojos`.
* **Postcondición:** Alerta en cola directiva de alta prioridad esperando el segundo botón.

---

### 3.3. Caso de Uso CU-03: Visación y Autorización Directiva de Emergencia (Botón 2)
* **Identificador:** `CU-03`
* **Nombre:** Autorizar Difusión Masiva Institucional (Activación de Segundo Botón - Doble Botón).
* **Actor Principal:** Vicerrector de Sede / Director de Asuntos Estudiantiles (DAE).
* **Trazabilidad:** HDU-04 | RF-05, RF-06.
* **Precondición:** Existe una alerta en estado `PENDIENTE_VISACION_DIRECTIVA`. El directivo cuenta con credencial biométrica o clave TOTP de doble factor (2FA).
* **Flujo Principal (Camino Feliz):**
  1. La autoridad directiva recibe notificación push interactiva en su smartphone institucional.
  2. Al pulsar la notificación, la app móvil solicita validación biométrica (Face ID / Huella digital) o PIN criptográfico de 6 dígitos.
  3. El sistema valida la biometría y presenta el panel ejecutivo de crisis: resumen del evento, fotos de terreno, pronóstico y recomendación pedagógica.
  4. La autoridad pulsa la acción **"Aprobar y Emitir Alerta Sede Masiva"**.
  5. El sistema solicita confirmación final indicando: *"Se notificará de inmediato a 4.302 estudiantes y 180 docentes de INACAP Sede Maipú"*.
  6. La autoridad desliza el control de confirmación irreversible (**Botón 2**).
  7. El sistema valida que el autor del Botón 2 sea distinto al autor del Botón 1 (Principio de Cuatro Ojos), genera el token de despacho criptográfico y cambia el estado de la alerta a `AUTORIZADA_PARA_DESPACHO`.
  8. El sistema invoca asíncronamente al microservicio de difusión push masivo.
* **Flujos Alternativos (`<<extend>>`):**
  * *4a. Rechazo o Desestimación de la Prealerta:* La autoridad considera que el evento no amerita suspensión y pulsa **"Desestimar Alerta"**, ingresando motivo obligatorio. El estado cambia a `RECHAZADA_POR_DIRECCION`.
  * *4b. Modificación del Mensaje Institucional:* La autoridad ajusta la redacción del comunicado oficial antes de firmar la aprobación.
* **Flujos de Excepción:**
  * *E1. Conflicto de Interés / Mismo Usuario:* Si el mismo usuario intenta pulsar ambos botones, el sistema aborta la transacción y registra el incidente en la bitácora de auditoría inmutable.
* **Postcondición:** Alerta encolada para transmisión masiva en tiempo real; registro de auditoría legal sellado.

---

### 3.4. Caso de Uso CU-04: Difusión Masiva Push y Sincronización en Tiempo Real
* **Identificador:** `CU-04`
* **Nombre:** Difundir Notificación Masiva Multicanal en Tiempo Real.
* **Actor Principal:** Microservicio de Notificaciones Push (Firebase Cloud Messaging - FCM).
* **Trazabilidad:** HDU-05 | RF-07, RNF-01 (Latencia < 2.0 s).
* **Precondición:** Alerta en estado `AUTORIZADA_PARA_DESPACHO` con payload estructurado (título, cuerpo, severidad, coordenadas, acciones requeridas).
* **Flujo Principal (Camino Feliz):**
  1. El microservicio de difusión consume el mensaje desde la cola de mensajería (Redis Streams / Cloudflare Queues).
  2. El sistema segmenta el universo de usuarios según filtros de jornada (Diurna / Vespertina) o geocercas activas.
  3. El sistema empaqueta lotes de 500 tokens de registro hacia la API FCM v1 con prioridad `HIGH` (despertar de pantalla y bypass de modo ahorro de batería).
  4. Firebase despacha las notificaciones push a los dispositivos móviles de la comunidad INACAP.
  5. En paralelo, el sistema emite el evento vía WebSocket (WSS) a todos los clientes web y pantallas informativas del hall central de Sede Maipú.
  6. El sistema contabiliza las confirmaciones de entrega (*receipts*) en la base de datos de telemetría.
  7. El sistema verifica que el 95% de los dispositivos activos hayan recibido el push en un tiempo total de tránsito inferior a **1.8 segundos**.
* **Flujos Alternativos:**
  * *2a. Difusión a Toda la Comunidad:* Alerta de máxima criticidad (ej: sismo mayor o suspensión total de sede) se envía al tópico global `topic_sede_maipu_all`.
* **Flujos de Excepción:**
  * *E1. Falla parcial en nodos de entrega FCM:* Los tokens inválidos o expirados son detectados, marcados para limpieza en BD y se reintenta el lote restante por canal alternativo WebPush / SMS crítico.
* **Postcondición:** 4.302 estudiantes notificados; latencia registrada en bitácora para control de KPI ISO/IEC 25010.

---

### 3.5. Caso de Uso CU-05: Emisión de Reporte Ciudadano Colaborativo
* **Identificador:** `CU-05`
* **Nombre:** Reportar Incidente en Tránsito o Alrededores por parte de la Comunidad.
* **Actor Principal:** Estudiante / Docente de Sede Maipú.
* **Trazabilidad:** HDU-06 | RF-08, RF-09.
* **Precondición:** Usuario autenticado en la App Móvil PWA y con permiso de geolocalización concedido en el navegador o dispositivo.
* **Flujo Principal (Camino Feliz):**
  1. El estudiante abre la app Alerta Sede en su celular y pulsa el botón flotante **"Reportar Incidente"**.
  2. El sistema captura las coordenadas GPS del dispositivo (Latitud, Longitud, Precisión en metros).
  3. El sistema valida que las coordenadas se encuentren dentro del radio operativo de Sede Maipú (comuna de Maipú y accesos viales críticos: Pajaritos, Vespucio, Autopista del Sol).
  4. El estudiante selecciona la categoría: *Anegamiento*, *Barricada / Protesta*, *Falla de Metro*, *Accidente de Tránsito* o *Semáforo Apagado*.
  5. El estudiante ingresa una breve descripción opcional y captura una fotografía con la cámara del teléfono.
  6. El estudiante pulsa **"Enviar Reporte Colaborativo"**.
  7. El sistema aplica compresión webP a la imagen en el cliente, envía el payload firmado al microservicio de reportes y almacena el registro en estado `EN_VALIDACION_COMUNITARIA`.
  8. El sistema publica el marcador en el mapa colaborativo en color ámbar tenue a la espera de confirmaciones.
* **Flujos Alternativos:**
  * *5a. Reporte Rápido (One-Tap):* El alumno solo pulsa "Metro Plaza Maipú colapsado" sin adjuntar foto.
* **Flujos de Excepción:**
  * *E1. Ubicación Fuera de Radio:* Si el GPS detecta que el alumno está en Viña del Mar o fuera del perímetro metropolitano de interés, el sistema advierte: *"Reporte no emitido: Tu ubicación excede el radio de contingencia de Sede Maipú"*.
* **Postcondición:** Marcador visible en mapa colaborativo; se inicia algoritmo de validación entre pares.

---

### 3.6. Caso de Uso CU-06: Moderación y Validación Comunitaria de Reportes
* **Identificador:** `CU-06`
* **Nombre:** Validar o Rechazar Reporte Colaborativo Mediante Votación Comunitaria y Moderación.
* **Actor Principal:** Comunidad Estudiantil (Pares) / Moderador de Operaciones.
* **Trazabilidad:** HDU-07 | RF-10.
* **Precondición:** Existe un reporte emitido en estado `EN_VALIDACION_COMUNITARIA` visible en el mapa.
* **Flujo Principal (Camino Feliz):**
  1. Otros estudiantes cercanos al punto geográfico ven el reporte en su mapa de ruta y reciben la consulta: *"¿Sigue ocurriendo este incidente?"*.
  2. Los estudiantes pulsan **"Confirmar (+1)"** o **"Desmentir (-1)"**.
  3. El sistema acumula los votos en memoria Redis.
  4. Al alcanzar 5 confirmaciones netas de usuarios verificados distintos:
     * El sistema cambia el estado del reporte a `VERIFICADO_POR_COMUNIDAD`.
     * El marcador en el mapa cambia a color rojo de alta visibilidad.
     * Se notifica al panel de Operaciones para su eventual escalamiento institucional.
* **Flujos Alternativos:**
  * *4a. Descarte Automático por Rechazo:* Si acumula 3 votos negativos netos, el reporte se oculta automáticamente y pasa a estado `DESCARTADO_FALSA_ALARMA`.
* **Flujos de Excepción:**
  * *E1. Detección de Spam / Cuentas Coludidas:* Si múltiples votos provienen de la misma IP o huella de dispositivo en menos de 10 segundos, el sistema anula los votos sospechosos y bloquea temporalmente la función social del infractor.
* **Postcondición:** Información depurada, precisa y sin contaminación de datos falsos.

---

## 4. VISTA LÓGICA (MODELO ESTRUCTURAL Y DINÁMICO)

### 4.1. Diagrama de Clases UML del Dominio del Sistema
El diagrama modela las entidades centrales del sistema, sus responsabilidades, atributos fuertemente tipados, métodos y multiplicidad de asociaciones.

```mermaid
classDiagram
    direction TB

    class Usuario {
        +UUID idUsuario
        +String rut
        +String nombres
        +String emailInstitucional
        +RolUsuario rol
        +Boolean activo
        +DateTime fechaCreacion
        +login(credenciales) TokenJWT
        +cambiarPassword(passActual, passNueva) Boolean
        +registrarTokenFCM(tokenDevice) Void
    }

    class RolUsuario {
        <<enumeration>>
        ESTUDIANTE
        DOCENTE
        OPERACIONES_SEDE
        DIRECTOR_SEDE
        ADMINISTRADOR_SISTEMA
    }

    class Alerta {
        +UUID idAlerta
        +String titulo
        +String descripcion
        +NivelSeveridad severidad
        +EstadoAlerta estado
        +TipoContingencia tipo
        +GeoPoint coordenadasSede
        +Decimal radioAfectacionKm
        +DateTime fechaDeteccion
        +DateTime fechaPublicacion
        +calcularTiempoRespuesta() Int
        +avanzarEstado(nuevoEstado, usuario) Void
    }

    class NivelSeveridad {
        <<enumeration>>
        VERDE_INFORMATIVA
        AMARILLA_PRECAUCION
        ROJA_EMERGENCIA_SEDE
    }

    class EstadoAlerta {
        <<enumeration>>
        INGESTADA_AUTO
        PRE_ALERTA_TECNICA
        PENDIENTE_VISACION
        AUTORIZADA_PARA_DESPACHO
        DIFUNDIDA_MASIVA
        CERRADA_FINALIZADA
        RECHAZADA_DIRECCION
    }

    class DobleBotonAutorizacion {
        +UUID idAutorizacion
        +UUID idAlerta
        +UUID idOperadorFirma1
        +DateTime fechaFirma1
        +String hashFirma1
        +UUID idDirectivoFirma2
        +DateTime fechaFirma2
        +String hashFirma2
        +Boolean cuatroOjosCumplido
        +validarReglaCuatroOjos() Boolean
        +generarTokenDespacho() String
    }

    class ReporteColaborativo {
        +UUID idReporte
        +UUID idUsuarioAutor
        +TipoContingencia tipoIncidente
        +String descripcion
        +String urlFotografia
        +GeoPoint ubicacionGPS
        +Int votosPositivos
        +Int votosNegativos
        +EstadoReporte estado
        +DateTime timestamp
        +agregarVoto(idUsuario, esPositivo) Boolean
        +revaluarEstadoComunitario() EstadoReporte
    }

    class FuenteExterna {
        +UUID idFuente
        +String nombreEntidad
        +String endpointURL
        +ProtocoloIngesta protocolo
        +Int frecuenciaSegundos
        +DateTime ultimaConsultaExitosa
        +ejecutarScraping() JSONPayload
        +evaluarUmbrales(datos) AlertaSugerida
    }

    class NotificacionPushDispositivo {
        +UUID idDespacho
        +UUID idAlerta
        +String deviceTokenFCM
        +DateTime fechaEnvio
        +DateTime fechaEntregaAcuse
        +Int latenciaMilisegundos
        +Boolean entregadoExitoso
    }

    Usuario "1" --> "1" RolUsuario : asignado
    Usuario "1" --> "0..*" ReporteColaborativo : publica
    Usuario "1" --> "0..*" NotificacionPushDispositivo : recibe
    Alerta "1" --> "1" NivelSeveridad : clasificada
    Alerta "1" --> "1" EstadoAlerta : transiciona
    Alerta "1" *-- "1" DobleBotonAutorizacion : blindada por
    Alerta "1" o-- "0..*" NotificacionPushDispositivo : despacha
    FuenteExterna "1" ..> "0..*" Alerta : sugiere
    DobleBotonAutorizacion "1" --> "1" Usuario : operador (Botón 1)
    DobleBotonAutorizacion "1" --> "1" Usuario : directivo (Botón 2)
```

---

### 4.2. Diagrama de Secuencia UML: Ciclo de Vida del Doble Botón y Difusión Push
Modela el comportamiento temporal e intercambio de mensajes entre los microservicios, actores y clientes para la aprobación colegiada de una alerta masiva.

```mermaid
sequenceDiagram
    autonumber
    actor Patricio as Operador Sede (Patricio Gómez)
    actor Vicerrector as Vicerrector Sede Maipú
    participant UI as Portal Web / App PWA
    participant APIGW as API Gateway (Edge Worker)
    participant SvcAlerta as Microservicio Alertas
    participant SvcAuth as Microservicio RBAC & Auth
    participant SvcPush as Microservicio Push FCM
    participant FCM as Google Firebase FCM
    actor Alumnos as 4.302 Estudiantes

    Patricio->>UI: Identifica anegamiento en Vespucio y presiona "Crear Prealerta"
    UI->>APIGW: POST /api/v1/alertas/prealerta (Bearer Token Operador)
    APIGW->>SvcAuth: Validar rol OPERACIONES_SEDE
    SvcAuth-->>APIGW: Token válido (ID: Patricio)
    APIGW->>SvcAlerta: registrarPrealerta(datos, firmaOperador)
    SvcAlerta->>SvcAlerta: Grabar Estado: PENDIENTE_VISACION
    SvcAlerta-->>UI: Prealerta creada exitosamente (ID: #ALT-2026-09)
    SvcAlerta->>SvcPush: notificarDirectivo(alertaId, rol: DIRECTOR_SEDE)
    SvcPush->>FCM: Push de alta prioridad a dispositivo de Vicerrector
    FCM-->>Vicerrector: Alerta directiva en pantalla: "Requiere Aprobación Sede Maipú"

    Note over Vicerrector, SvcAlerta: REGLA DE CUATRO OJOS (BOTÓN 2)
    Vicerrector->>UI: Abre notificación, valida Face ID y revisa informe
    Vicerrector->>UI: Desliza control "Aprobar Difusión Masiva (Botón 2)"
    UI->>APIGW: POST /api/v1/alertas/autorizar-doble-boton
    APIGW->>SvcAuth: Validar rol DIRECTOR_SEDE
    SvcAuth-->>APIGW: Token válido (ID: Vicerrector)
    APIGW->>SvcAlerta: validarYDespachar(alertaId, idDirectivo)
    
    alt ¿El operador y el directivo son la misma persona?
        SvcAlerta-->>APIGW: ERROR 400: Violación Principio 4-Ojos
        APIGW-->>UI: Transacción Rechazada
    else Autorizadores Distintos (Validación Exitosa)
        SvcAlerta->>SvcAlerta: Sellar Token Despacho SHA-256
        SvcAlerta->>SvcAlerta: Actualizar Estado: AUTORIZADA_PARA_DESPACHO
        SvcAlerta->>SvcPush: dispararBroadcastFCM(alertaId, topico: "sede_maipu")
        
        par Despacho Masivo Concurrente (< 2.0 s)
            SvcPush->>FCM: POST batch 4.302 registros (High Priority)
            FCM-->>Alumnos: Notificación emergente en 4.302 celulares
        and WebSockets en Vivo
            SvcPush->>UI: Broadcast WSS a pantallas de sede y navegadores
        end
        
        SvcAlerta-->>UI: Confirmación de Despacho Masivo: 100% en cola
    end
```

---

## 5. VISTA DE DESARROLLO (COMPONENTES Y MICROSERVICIOS)

Para dar estricto cumplimiento a la indicación del profesor Manuel Rojas (*«Tiene que ser de microservicios... le crea una arquitectura por lo menos para probarlo»*), se estructura el sistema en una **Arquitectura de Microservicios Desacoplada y Orientada a Eventos**.

```mermaid
graph TB
    subgraph Cliente ["Capa de Presentación (Frontend Multiplataforma)"]
        PWA["PWA Estudiante / Docente\n(React 18 + Tailwind + Vite)"]
        AdminWeb["Panel Operaciones & Directivo\n(Next.js App Router + Dashboard)"]
        TVHall["Pantalla Digital Hall Maipú\n(Kiosco Web Fullscreen WSS)"]
    end

    subgraph Perimetro ["Capa de Entrada y Seguridad Perimetral"]
        EdgeGW["Cloudflare Edge API Gateway\n(WAF, DDoS Protection, Rate Limiting)"]
        ReverseProxy["Reverse Proxy & Routing\n(TLS 1.3 Termination / SSL)"]
    end

    subgraph Microservicios ["Capa de Negocio (Arquitectura de Microservicios)"]
        MS_Auth["MS-01: Autenticación & RBAC\n(JWT, OAuth2 INACAP, Biometría)"]
        MS_Ingesta["MS-02: Ingesta & Scrapers\n(APIs Clima, Red Movilidad, Metro)"]
        MS_Escalamiento["MS-03: Escalamiento Doble Botón\n(Principio 4-Ojos, Reglas de Decisión)"]
        MS_Push["MS-04: Difusión Push Masivo\n(FCM v1 Engine, WebSockets Server)"]
        MS_Reportes["MS-05: Reportes Colaborativos\n(GPS Geofence, Votación Social)"]
    end

    subgraph Persistencia ["Capa de Persistencia y Caché"]
        PostgreSQL[("PostgreSQL 16 Cluster\n(Tablas Relacionales, DDL 3FN,\nÍndices B-Tree, Auditoría)")]
        RedisCache[("Redis 7 In-Memory\n(Caché de Umbrales, Rate Limits,\nVotación en Vivo, Pub/Sub)")]
        ObjectStorage[("S3 / Cloudflare R2\n(Imágenes Reportes Comprimidas)")]
    end

    subgraph Externos ["Sistemas Externos Integrados"]
        APIMeteo["Dirección Meteorológica de Chile"]
        APIMetro["Metro de Santiago API / Feed"]
        GoogleFCM["Google Firebase Cloud Messaging"]
    end

    Cliente --> EdgeGW
    EdgeGW --> ReverseProxy
    ReverseProxy --> MS_Auth
    ReverseProxy --> MS_Ingesta
    ReverseProxy --> MS_Escalamiento
    ReverseProxy --> MS_Push
    ReverseProxy --> MS_Reportes

    MS_Ingesta --> APIMeteo
    MS_Ingesta --> APIMetro
    MS_Push --> GoogleFCM

    MS_Auth --> PostgreSQL
    MS_Escalamiento --> PostgreSQL
    MS_Reportes --> PostgreSQL
    MS_Reportes --> ObjectStorage

    MS_Ingesta --> RedisCache
    MS_Escalamiento --> RedisCache
    MS_Reportes --> RedisCache
    MS_Push --> RedisCache
```

### 5.1. Justificación de Desacoplamiento de Componentes
1. **Aislamiento de Fallas:** Si la API meteorológica de la DMC sufre una caída de servicio (HTTP 504), el microservicio `MS-02` reintenta en segundo plano sin congelar la app de los alumnos ni afectar la emisión manual de alertas (`MS-03`).
2. **Escalabilidad Elástica en Contingencias:** Durante un temporal o huelga de transporte, la demanda se concentra en la lectura de estados y recepción push. Los microservicios `MS-04` (Push) y `MS-05` (Reportes) escalan horizontalmente de forma independiente sin sobrecargar el servicio de autenticación.
3. **Mantenibilidad y Despliegue Continuo (CI/CD):** Cada microservicio posee su propio repositorio o contenedor Docker, permitiendo actualizar el algoritmo de votación ciudadana sin alterar la lógica de visación del Doble Botón.

---

## 6. VISTA DE PROCESOS (MODELAMIENTO BPMN 2.0)

La Vista de Procesos modela formalmente el flujo de negocio del **Doble Botón (Principio de Cuatro Ojos)**, detallando piscinas (*pools*), carriles (*lanes*), compuertas y temporizadores de contingencia.

```mermaid
flowchart TD
    subgraph Pool_Alerta_Sede ["Proceso de Negocio: Gestión Integral de Crisis y Alerta Temprana (BPMN 2.0)"]
        direction TB

        subgraph Lane_Sistema ["Carril: Sistema Automatizado (Scrapers & Sensores)"]
            E_Inicio([Inicio: Ciclo Ingesta Cada 180s]) --> Act_Scraping[Monitorear APIs Clima, Metro y Tráfico]
            Act_Scraping --> Gate_Umbral{¿Supera Umbral Crítico?}
            Gate_Umbral -- No --> E_Fin_Ciclo([Fin: Registro Normal])
            Gate_Umbral -- Sí --> Act_PrealertaSys[Generar Evento Prealerta Técnica]
        end

        subgraph Lane_Operaciones ["Carril: Operaciones Sede Maipú (Patricio Gómez)"]
            Act_PrealertaSys --> Act_RevisarTerreno[Verificar Situación en Terreno y Accesos Sede]
            Act_RevisarTerreno --> Gate_Merito{¿Amerita Alerta Institucional?}
            Gate_Merito -- No --> Act_DescartarOp[Cerrar Incidente en Bitácora]
            Gate_Merito -- Sí --> Act_Boton1[ACTIVAR BOTÓN 1: Firma Criptográfica Operador]
        end

        subgraph Lane_Direccion ["Carril: Vicerrectoría / Dirección Sede Maipú"]
            Act_Boton1 --> Act_NotifDirectivo[Recepción de Solicitud de Visación en Celular]
            Act_NotifDirectivo --> Act_ValidarBio[Autenticación Biométrica / 2FA]
            Act_ValidarBio --> Gate_Aprobacion{¿Aprueba Medida Académica y Suspensión?}
            Gate_Aprobacion -- Rechaza --> Act_RechazarDir[Rechazar Alerta con Justificación]
            Gate_Aprobacion -- Aprueba --> Act_Boton2[ACTIVAR BOTÓN 2: Refrendo Directivo Colegiado]
        end

        subgraph Lane_Difusion ["Carril: Motor de Despacho Masivo (FCM & WebSockets)"]
            Act_Boton2 --> Act_GenerarBatch[Segmentar Población: 4.302 Estudiantes y Docentes]
            Act_GenerarBatch --> Act_PushFCM[Despachar Notificaciones Push Concurrente]
            Act_PushFCM --> Act_ActualizarHall[Actualizar Pantallas Hall Central y App Móvil]
            Act_ActualizarHall --> Act_MedirKPI[Medir Latencia: Verificar < 2.0s]
            Act_MedirKPI --> E_Fin_Exito([Fin del Proceso: Sede y Alumnado Protegidos])
        end
    end
```

---

## 7. VISTA FÍSICA Y DE DESPLIEGUE (INFRAESTRUCTURA Y RED)

La Vista Física describe la topología de red, los protocolos de comunicación y la distribución de los componentes en infraestructura de nube y dispositivos finales.

```mermaid
graph TB
    subgraph Zona_Clientes ["Dispositivos de Usuario Final"]
        Smartphone["Smartphone Estudiante (Android / iOS)\n- Service Worker PWA\n- FCM Client SDK"]
        AdminPC["Estación Trabajo Operaciones Sede\n- Chrome / Edge HTTPS\n- WebSocket Client"]
        SmartTV["Pantalla Informativa Hall Sede\n- Raspberry Pi 4 / Kiosco Web WSS"]
    end

    subgraph Red_Perimetral ["Red Perimetral & Edge (Cloudflare CDN)"]
        WAF["Cloudflare Web Application Firewall\n- TLS 1.3 / HSTS\n- Mitigación DDoS Layer 7"]
        EdgeWorkers["Cloudflare Workers (Edge Functions)\n- Validación JWT Token\n- Routing Dinámico"]
    end

    subgraph Cluster_App ["Capa de Cómputo de Aplicación (Docker / Kubernetes)"]
        ContainerAuth["Contenedor: Auth-Service\n(Node.js / Express - Port 3001)"]
        ContainerAlert["Contenedor: Alert-Service\n(Node.js / TypeScript - Port 3002)"]
        ContainerPush["Contenedor: Push-Service\n(Go / High Concurrency - Port 3003)"]
        ContainerReport["Contenedor: Report-Service\n(Node.js / Fastify - Port 3004)"]
    end

    subgraph Capa_Datos ["Capa de Datos Transaccional y de Mensajería"]
        PG_Master[("PostgreSQL 16 Serverless (Supabase)\n- SSL Mode: Required\n- Connection Pooling PgBouncer\n- Latencia Query < 200ms")]
        Redis_Cluster[("Redis Cluster 7.2\n- En memoria / Latencia < 5ms\n- Rate Limiting & Pub/Sub")]
    end

    Smartphone -- "HTTPS (Port 443) / WSS (Port 443)" --> WAF
    AdminPC -- "HTTPS (Port 443)" --> WAF
    SmartTV -- "WSS (Port 443)" --> WAF

    WAF --> EdgeWorkers
    EdgeWorkers --> ContainerAuth
    EdgeWorkers --> ContainerAlert
    EdgeWorkers --> ContainerPush
    EdgeWorkers --> ContainerReport

    ContainerAuth --> PG_Master
    ContainerAlert --> PG_Master
    ContainerAlert --> Redis_Cluster
    ContainerPush --> Redis_Cluster
    ContainerReport --> PG_Master
    ContainerReport --> Redis_Cluster
```

---

## 8. MODELO DE DATOS RELACIONAL Y SCRIPT DDL (POSTGRESQL)

### 8.1. Normalización Relacional
El esquema de datos ha sido diseñado bajo estricta normalización:
* **Primera Forma Normal (1FN):** Atributos atómicos, ausencia de listas repetitivas en columnas y definición explícita de Claves Primarias (`UUIDv4`).
* **Segunda Forma Normal (2FN):** Todas las columnas no clave dependen funcionalmente de la totalidad de la clave primaria.
* **Tercera Forma Normal (3FN):** No existen dependencias transitivas entre columnas no clave; los estados, severidades y roles residen en catálogos estructurados o tipos ENUM seguros.

### 8.2. Diagrama Entidad-Relación (MER)
```mermaid
erDiagram
    USUARIOS ||--o{ ALERTAS_CREADAS : genera
    USUARIOS ||--o{ REPORTES_COLABORATIVOS : emite
    USUARIOS ||--o{ VOTOS_REPORTES : emite
    USUARIOS ||--o{ AUDITORIA_LOGS : acciona
    USUARIOS ||--o{ TOKENS_DISPOSITIVOS : registra

    ALERTAS ||--|| DOBLE_BOTON_AUTORIZACIONES : requiere
    ALERTAS ||--o{ DESPACHOS_PUSH : genera
    ALERTAS }|--|| FUENTES_EXTERNAS : origina

    REPORTES_COLABORATIVOS ||--o{ VOTOS_REPORTES : recibe

    USUARIOS {
        uuid id_usuario PK
        varchar_20 rut UK
        varchar_150 nombres
        varchar_150 apellidos
        varchar_150 email_institucional UK
        varchar_255 password_hash
        varchar_30 rol
        boolean activo
        timestamp_tz fecha_creacion
    }

    ALERTAS {
        uuid id_alerta PK
        varchar_150 titulo
        text descripcion
        varchar_30 severidad
        varchar_30 estado
        varchar_30 tipo_contingencia
        decimal latitud_sede
        decimal longitud_sede
        decimal radio_afectacion_km
        uuid fuente_externa_id FK
        timestamp_tz fecha_deteccion
        timestamp_tz fecha_publicacion
    }

    DOBLE_BOTON_AUTORIZACIONES {
        uuid id_autorizacion PK
        uuid id_alerta FK,UK
        uuid id_operador_boton_1 FK
        timestamp_tz fecha_firma_boton_1
        varchar_64 hash_firma_boton_1
        uuid id_directivo_boton_2 FK
        timestamp_tz fecha_firma_boton_2
        varchar_64 hash_firma_boton_2
        boolean regla_cuatro_ojos_ok
        varchar_128 token_despacho_seguro
    }

    REPORTES_COLABORATIVOS {
        uuid id_reporte PK
        uuid id_usuario_autor FK
        varchar_30 tipo_incidente
        text descripcion
        varchar_255 url_fotografia
        decimal latitud
        decimal longitud
        integer votos_favor
        integer votos_contra
        varchar_30 estado
        timestamp_tz fecha_reporte
    }

    DESPACHOS_PUSH {
        uuid id_despacho PK
        uuid id_alerta FK
        varchar_255 token_dispositivo
        timestamp_tz fecha_envio
        timestamp_tz fecha_entrega
        integer latencia_ms
        boolean entregado_exitoso
    }
```

### 8.3. Script DDL de Implementación (PostgreSQL 16) con Índices B-Tree
El siguiente script contiene la creación formal de tablas, restricciones de integridad referencial, checks de seguridad e índices B-Tree optimizados para asegurar que las consultas de tablero y autenticación se resuelvan en **menos de 200 ms**:

```sql
-- =============================================================================
-- PROYECTO: ALERTA SEDE (INACAP SEDE MAIPÚ) - PROYECTO INTEGRADO TIHV43
-- AUTOR: ALEXIS FERRADA PÉREZ | EVALUADOR: MANUEL ESTEBAN ROJAS VILLARROEL
-- SCRIPT DDL: BASE DE DATOS RELACIONAL NORMALIZADA (3FN)
-- MOTOR: POSTGRESQL 16 | ESTÁNDAR ISO/IEC 25010 (< 200ms)
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. TABLA: USUARIOS (Comunidad INACAP y Autoridades)
CREATE TABLE usuarios (
    id_usuario UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    rut VARCHAR(20) NOT NULL UNIQUE,
    nombres VARCHAR(150) NOT NULL,
    apellidos VARCHAR(150) NOT NULL,
    email_institucional VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(30) NOT NULL CHECK (rol IN ('ESTUDIANTE', 'DOCENTE', 'OPERACIONES_SEDE', 'DIRECTOR_SEDE', 'ADMIN_SISTEMA')),
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_email_inacap CHECK (email_institucional LIKE '%@inacapmail.cl' OR email_institucional LIKE '%@inacap.cl')
);

CREATE INDEX idx_usuarios_email ON usuarios USING btree (email_institucional);
CREATE INDEX idx_usuarios_rol ON usuarios USING btree (rol);

-- 2. TABLA: FUENTES EXTERNAS (APIs Scrapeadas)
CREATE TABLE fuentes_externas (
    id_fuente UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nombre_entidad VARCHAR(100) NOT NULL,
    endpoint_url VARCHAR(255) NOT NULL,
    protocolo VARCHAR(20) NOT NULL DEFAULT 'REST_JSON',
    frecuencia_segundos INTEGER NOT NULL DEFAULT 180,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    ultima_consulta_exitosa TIMESTAMP WITH TIME ZONE
);

-- 3. TABLA: ALERTAS INSTITUCIONALES
CREATE TABLE alertas (
    id_alerta UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    titulo VARCHAR(150) NOT NULL,
    descripcion TEXT NOT NULL,
    severidad VARCHAR(30) NOT NULL CHECK (severidad IN ('VERDE_INFORMATIVA', 'AMARILLA_PRECAUCION', 'ROJA_EMERGENCIA_SEDE')),
    estado VARCHAR(35) NOT NULL DEFAULT 'INGESTADA_AUTO' 
        CHECK (estado IN ('INGESTADA_AUTO', 'PRE_ALERTA_TECNICA', 'PENDIENTE_VISACION', 'AUTORIZADA_PARA_DESPACHO', 'DIFUNDIDA_MASIVA', 'CERRADA_FINALIZADA', 'RECHAZADA_DIRECCION')),
    tipo_contingencia VARCHAR(40) NOT NULL CHECK (tipo_contingencia IN ('CLIMATICA_LLUVIA', 'CORTE_METRO', 'BLOQUEO_TRANSITO_VESPUCIO', 'CORTE_SUMINISTRO', 'SEGURIDAD_PUBLICA', 'OTRO')),
    latitud_sede NUMERIC(10, 7) NOT NULL DEFAULT -33.5098250, -- Coordenada INACAP Maipú
    longitud_sede NUMERIC(10, 7) NOT NULL DEFAULT -70.7573880,
    radio_afectacion_km NUMERIC(5, 2) NOT NULL DEFAULT 3.00,
    fuente_externa_id UUID REFERENCES fuentes_externas(id_fuente) ON DELETE SET NULL,
    fecha_deteccion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    fecha_publicacion TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_alertas_estado_fecha ON alertas USING btree (estado, fecha_deteccion DESC);
CREATE INDEX idx_alertas_severidad ON alertas USING btree (severidad);

-- 4. TABLA: DOBLE BOTÓN DE AUTORIZACIÓN (PRINCIPIO DE CUATRO OJOS)
CREATE TABLE doble_boton_autorizaciones (
    id_autorizacion UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_alerta UUID NOT NULL UNIQUE REFERENCES alertas(id_alerta) ON DELETE CASCADE,
    id_operador_boton_1 UUID NOT NULL REFERENCES usuarios(id_usuario),
    fecha_firma_boton_1 TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    hash_firma_boton_1 VARCHAR(64) NOT NULL,
    id_directivo_boton_2 UUID REFERENCES usuarios(id_usuario),
    fecha_firma_boton_2 TIMESTAMP WITH TIME ZONE,
    hash_firma_boton_2 VARCHAR(64),
    regla_cuatro_ojos_ok BOOLEAN NOT NULL DEFAULT FALSE,
    token_despacho_seguro VARCHAR(128),
    CONSTRAINT chk_distintos_firmantes CHECK (id_operador_boton_1 <> id_directivo_boton_2)
);

CREATE INDEX idx_doble_boton_alerta ON doble_boton_autorizaciones USING btree (id_alerta);

-- 5. TABLA: REPORTES COLABORATIVOS DE ESTUDIANTES
CREATE TABLE reportes_colaborativos (
    id_reporte UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_usuario_autor UUID NOT NULL REFERENCES usuarios(id_usuario),
    tipo_incidente VARCHAR(40) NOT NULL,
    descripcion TEXT,
    url_fotografia VARCHAR(255),
    latitud NUMERIC(10, 7) NOT NULL,
    longitud NUMERIC(10, 7) NOT NULL,
    votos_favor INTEGER NOT NULL DEFAULT 1,
    votos_contra INTEGER NOT NULL DEFAULT 0,
    estado VARCHAR(30) NOT NULL DEFAULT 'EN_VALIDACION_COMUNITARIA' 
        CHECK (estado IN ('EN_VALIDACION_COMUNITARIA', 'VERIFICADO_POR_COMUNIDAD', 'DESCARTADO_FALSA_ALARMA', 'ELEVADO_A_OPERACIONES')),
    fecha_reporte TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_reportes_estado_fecha ON reportes_colaborativos USING btree (estado, fecha_reporte DESC);
CREATE INDEX idx_reportes_geoloc ON reportes_colaborativos USING btree (latitud, longitud);

-- 6. TABLA: TELEMETRÍA DE DESPACHOS PUSH (CONTROL DE KPI < 2.0s)
CREATE TABLE despachos_push (
    id_despacho UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    id_alerta UUID NOT NULL REFERENCES alertas(id_alerta) ON DELETE CASCADE,
    token_dispositivo VARCHAR(255) NOT NULL,
    fecha_envio TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_entrega TIMESTAMP WITH TIME ZONE,
    latencia_ms INTEGER,
    entregado_exitoso BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE INDEX idx_despachos_alerta ON despachos_push USING btree (id_alerta, entregado_exitoso);
```

---

## 9. MODELO DE NAVEGACIÓN Y ARQUITECTURA DE INFORMACIÓN (UI/UX)

### 9.1. Modelo HDGM / OOHDM (Árbol Jerárquico de Navegación)
En cumplimiento con el estándar de diseño web y móvil, la navegación se estructura en un modelo jerárquico accesible con no más de **2 clics** de profundidad para las funciones de emergencia:

```text
Nivel 0: Acceso / Pantalla Principal (PWA Pública / Kiosco Hall)
├── Nivel 1: Semáforo y Alerta Activa de Sede (Verde / Amarilla / Roja)
├── Nivel 1: Mapa Interactivo de Contingencias en Vivo (Maipú Radius 3 km)
│   ├── Nivel 2: Detalle de Incidente Vial / Meteorológico
│   └── Nivel 2: Formulario de Reporte Colaborativo (Estudiante Autenticado)
├── Nivel 1: Historial de Comunicados Oficiales Institucionales
└── Nivel 1: Consola Administrativa Segura (RBAC)
    ├── Nivel 2: Bandeja de Prealertas de Operaciones (Botón 1)
    └── Nivel 2: Panel Directivo de Visación de Emergencia (Botón 2 - 4 Ojos)
```

---

## 10. CIBERSEGURIDAD, CALIDAD Y PRUEBAS (ISO/IEC 25010)

### 10.1. Matriz de Mitigación OWASP Top 10 y Ley N° 21.663
* **A01: Broken Access Control:** Enmascaramiento de rutas mediante middleware RBAC en Edge Gateway. Verificación criptográfica obligatoria para impedir que un rol de estudiante o de operaciones ejecute el Botón 2 directivo.
* **A02: Cryptographic Failures:** Comunicación 100% cifrada bajo protocolo TLS 1.3 con certificados HSTS forzados. Claves y hashes de auditoría generados con algoritmo SHA-256 / bcrypt salt 12.
* **A03: Injection (SQLi / NoSQLi):** Uso de ORM Prisma y consultas preparadas parametrizadas en PostgreSQL, bloqueando la concatenación cruda de cadenas.
* **A07: Identification and Authentication Failures:** Tokens JWT firmados asimétricamente (RS256) con ciclo de expiración corto (15 minutos) y refresh tokens rotativos blindados con cookie `HttpOnly`, `SameSite=Strict`.

### 10.2. Matriz de Pruebas de Software
| Tipo de Prueba | Componente Evaluado | Criterio de Éxito / KPI | Herramienta de Soporte |
| :--- | :--- | :--- | :--- |
| **Caja Blanca** | Algoritmo Regla de Cuatro Ojos (`DobleBotonAutorizacion`) | Cobertura lógica de ramas del 100%. Aborta si `operador == directivo`. | Jest / Vitest |
| **Caja Blanca** | Scraper de Umbrales Meteorológicos | Validación de valores límite (Lluvia = 14.9 mm -> Normal; 15.0 mm -> Alerta). | PyTest / Unit |
| **Caja Negra** | Despacho Masivo Concurrente FCM | Inyección de carga a 4.302 registros. Latencia total de entrega `< 2.0 s`. | k6 / Apache JMeter |
| **Caja Negra** | Consultas SQL de Tablero Alertas | Tiempo de ejecución de query de mapa y alertas activas `< 200 ms`. | pg_stat_statements / EXPLAIN ANALYZE |
| **Caja Negra** | Geocerca de Reporte Ciudadano | Rechazo de coordenadas fuera de la comuna de Maipú (`400 Bad Request`). | Postman / Newman |

---

## 11. CONCLUSIÓN Y PRÓXIMOS PASOS

La arquitectura aquí formalizada resuelve integralmente las exigencias académicas y de ingeniería formuladas por el docente Manuel Esteban Rojas Villarroel. La articulación de las **4+1 Vistas**, el soporte de **Microservicios Desacoplados**, el modelado **BPMN 2.0 del Doble Botón** y el esquema **DDL PostgreSQL 3FN indexado** dotan a **Alerta Sede** del rigor técnico exigido para un Proyecto de Título en INACAP.

Este documento sirve como base técnica inmediata para continuar con la implementación y refinamiento de los prototipos en la plataforma Windows mediante Antigravity.
