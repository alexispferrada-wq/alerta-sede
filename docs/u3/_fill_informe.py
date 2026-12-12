#!/usr/bin/env python3
"""
Helper para rellenar el informe U3 preservando el formato INACAP.
Idempotente: si una sección ya tiene contenido, no la duplica.
Uso: python3 _fill_informe.py
"""
from docx import Document

DOC = "INFORME_FINAL_SUMATIVA_03_Alerta_Sede.docx"


def find_heading(doc, text):
    for p in doc.paragraphs:
        if p.text.strip() == text.strip():
            return p
    raise SystemExit(f"Encabezado no encontrado: {text}")


def section_is_filled(doc, heading):
    anchor = find_heading(doc, heading)
    idx = next(i for i, p in enumerate(doc.paragraphs) if p._p is anchor._p)
    for p in doc.paragraphs[idx + 1:]:
        if p.style.name.startswith("Heading"):
            return False
        if p.text.strip():
            return True
    return False


def insert_blocks_after(doc, heading, blocks):
    anchor = find_heading(doc, heading)
    cursor = anchor
    for kind, text in blocks:
        p = doc.add_paragraph()
        if kind == "bullet":
            p.style = doc.styles["List Paragraph"]
            p.add_run("\u2022 " + text)
        else:
            p.add_run(text)
        cursor._p.addnext(p._p)
        cursor = p
    return anchor


def fill(doc, heading, blocks):
    if section_is_filled(doc, heading):
        print(f"  (ya lleno) {heading}")
        return
    insert_blocks_after(doc, heading, blocks)
    print(f"  + {heading}")


def insert_after_text(doc, startswith, blocks, marker, label):
    """Inserta bloques después del primer párrafo que parte con `startswith` (idempotente por `marker`)."""
    if any(marker in p.text for p in doc.paragraphs):
        print(f"  (ya registrado) {label} en 5.1.1")
        return
    anchor = next((p for p in doc.paragraphs if p.text.strip().startswith(startswith)), None)
    if anchor is None:
        raise SystemExit(f"No se encontro parrafo inicial: {startswith}")
    cursor = anchor
    for kind, text in blocks:
        p = doc.add_paragraph()
        if kind == "bullet":
            p.style = doc.styles["List Paragraph"]
            p.add_run("\u2022 " + text)
        else:
            p.add_run(text)
        cursor._p.addnext(p._p)
        cursor = p
    print(f"  + {label} en 5.1.1")


def fill_cover(path):
    """Completa los cuadros de texto de la portada (document.xml) sin tocar el formato."""
    import os
    import zipfile

    from lxml import etree

    W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    def q(tag):
        return f"{{{W}}}{tag}"

    zin = zipfile.ZipFile(path)
    root = etree.fromstring(zin.read("word/document.xml"))
    for box in root.iter(q("txbxContent")):
        for p in box.iter(q("p")):
            ts = p.findall(f".//{q('t')}")
            if not ts:
                continue
            first = ts[0].text or ""
            if first.startswith("Asignatura:"):
                ts[0].text = "Asignatura: Proyecto Integrado (TIHV43)"
            elif first.startswith("Sección:"):
                ts[0].text = "Sección: V-FB50-N4-P14-C1/V Maipú FB5"
            elif first.startswith("Nombre del docente:") and len(ts) > 1:
                ts[1].text = " Manuel Esteban Rojas Villarroel"
            elif first.startswith("Nombre de los integrantes"):
                ts[0].text = "Nombre de los integrantes del grupo: Alexis Ferrada Pérez (Grupo G08)"
            elif first.startswith("Fecha de entrega") and len(ts) > 1:
                ts[1].text = ": 15 de diciembre de 2026"
    new_xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
    tmp = path + ".tmp.docx"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = new_xml if item.filename == "word/document.xml" else zin.read(item.filename)
            zout.writestr(item, data)
    zin.close()
    os.replace(tmp, path)
    print("  + portada (cuadros de texto)")


def main():
    d = Document(DOC)

    # ================= SECCIÓN I =================
    fill(d, "1.1. Estructura del Equipo y Roles Asignados", [
        ("p", "El proyecto Alerta Sede fue desarrollado bajo una estructura de equipo unipersonal (Grupo G08), en la que el estudiante Alexis Ferrada Pérez asumió la totalidad de los roles del ciclo de vida del software. La distribución de responsabilidades se organizó por fase metodológica del proyecto, garantizando trazabilidad y continuidad entre las unidades 1, 2 y 3."),
        ("bullet", "Analista de Sistemas y Levantamiento de Requerimientos (Unidad 1)."),
        ("bullet", "Arquitecto de Solución y Diseño 4+1 de Microservicios (Unidad 2)."),
        ("bullet", "Desarrollador Full-Stack — Frontend y Backend (Unidad 3)."),
        ("bullet", "Administrador de Base de Datos — Modelo relacional y no relacional (Unidad 3)."),
        ("bullet", "QA / Tester — Plan, ejecución y validación de pruebas (Unidad 3)."),
        ("bullet", "Documentador y Gestor de Proyecto — Informes y tablero Kanban (todas las unidades)."),
    ])
    fill(d, "1.2. Perfiles, Calificaciones y Funciones Relevantes por Integrante", [
        ("p", "Alexis Ferrada Pérez — Estudiante del Área de Tecnologías de Información y Ciberseguridad, INACAP Sede Maipú. Durante el proyecto integró las funciones de análisis, diseño, desarrollo y aseguramiento de calidad, aplicando metodología ágil Kanban y control de versiones Git/GitHub para mantener la trazabilidad de cada entrega."),
        ("p", "Funciones relevantes por unidad:"),
        ("bullet", "Unidad 1 — Diagnóstico: técnica de los 5 porqués, levantamiento de requerimientos, objetivos SMART y matriz de trazabilidad."),
        ("bullet", "Unidad 2 — Diseño: arquitectura de microservicios desacoplados, modelo 4+1 de Kruchten, modelo de datos normalizado (3FN) y diseño UX/UI."),
        ("bullet", "Unidad 3 — Implementación: desarrollo frontend (React), backend (Node.js), base de datos (PostgreSQL), patrones de seguridad y plan de pruebas."),
    ])

    # ================= SECCIÓN II =================
    fill(d, "2.1. Objetivo General", [
        ("p", "Diseñar, implementar y desplegar la solución de software Alerta Sede, un sistema integral de alerta temprana ante contingencias críticas del entorno perimetral (lluvias torrenciales y anegamientos, protestas y cortes viales, accidentes de tránsito, noticias comunales y reportes colaborativos de alumnos) para INACAP Sede Maipú, integrado al ecosistema móvil de la comunidad educativa, que articule un flujo de escalamiento institucional con Doble Botón (Principio de Doble Control: Administrador de Operaciones y Vicerrector de Sede) y aproveche la identidad institucional del usuario para comunicar resoluciones preventivas certificadas en menos de 2 segundos antes del inicio del traslado hacia la sede."),
    ])

    fill(d, "2.2. Objetivos Específicos", [
        ("bullet", "OE 1 (Autenticación y Segmentación RBAC): Diseñar e integrar el mecanismo de autenticación y control de acceso basado en roles (RBAC), utilizando la identidad institucional de INACAP (RUT y sede) para segmentar vistas y permisos (Estudiante, Docente, Administrador de Operaciones, Vicerrector de Sede) sin requerir registros externos ni almacenar credenciales sensibles. Métrica (SMART): 100% de cobertura sobre los 4.302 usuarios de Sede Maipú (4.120 alumnos y 182 docentes) segmentados sin errores de asignación territorial y con 0 almacenamiento de contraseñas sensibles (principio de mínimo privilegio y Ley N° 19.628)."),
        ("bullet", "OE 2 (Ingesta y Monitoreo Multi-Riesgo Perimetral): Diseñar e implementar el módulo de ingesta y consolidación de datos perimetrales en tiempo real, centralizando los 5 pilares críticos del entorno de Sede Maipú (precipitaciones Open-Meteo, bloqueos en Av. Pajaritos / Metro Bueras, accidentes en Vespucio Sur, alertas Senapred y reportes de la comunidad). Métrica (SMART): ingesta continua con ciclos de actualización cada 60 minutos en régimen normal y menor a 5 minutos ante alertas críticas, con umbral automático de disparo preventivo fijado en precipitaciones > 5.0 mm/h o interrupción del eje vial."),
        ("bullet", "OE 3 (Gobernanza y Escalamiento Institucional con Doble Botón): Implementar el flujo de gobernanza y escalamiento jerárquico bajo el Principio de Doble Control (Four-Eyes Principle), estructurando el 1.° Botón de Determinación Operativa para el Administrador de Sede y el 2.° Botón de Autorización Directiva con validación biométrica FaceID para el Vicerrector de Sede. Métrica (SMART): reducción del tiempo de ciclo de toma de decisiones y despacho de 45-60 minutos a menos de 60 segundos netos, garantizando el 100% de no repudio legal mediante firma biométrica auditable con estricto apego a la Ley Marco de Ciberseguridad N° 21.663."),
        ("bullet", "OE 4 (Difusión Masiva Push de Baja Latencia): Desarrollar el subsistema de notificación push masiva de alta concurrencia y baja latencia, asegurando la entrega inmediata de la alerta oficial certificada (con doble firma institucional y canalización a Teams) a la comunidad educativa. Métrica (SMART): latencia de entrega garantizada menor a 2.0 segundos despachada concurrentemente a los 4.302 dispositivos de Sede Maipú, manteniendo una tasa de entrega exitosa superior al 99.5%."),
        ("bullet", "OE 5 (Red Colaborativa de Alumnos y Feed en Tiempo Real): Habilitar el canal de comunicación bidireccional y crowdsourcing verificado, permitiendo a estudiantes y docentes en trayecto reportar incidentes perimetrales con evidencia fotográfica geolocalizada y consultar el estado del entorno en un feed comunitario. Métrica (SMART): procesamiento, compresión y publicación del reporte en feed en menos de 1.5 segundos, con una tasa del 100% de sanitización y eliminación de metadatos EXIF privados (protección estricta de identidad según Ley N° 19.628)."),
        ("bullet", "OE 6 (Gestión del Ciclo de Vida y Productividad Técnica): Planificar, gestionar y verificar el esfuerzo técnico mediante el modelo Kanban estándar de 3 columnas (Por hacer, Haciendo, Terminado) y el modelo de Ingeniería de Software Aumentada, controlando rigurosamente las horas-hombre y el presupuesto. Métrica (SMART): cumplimiento estricto de las 9 semanas exactas (63 días corridos), 108 Horas-Hombre (HH) netas estimadas (ahorro cuantificado del 35,7% frente a las 168 HH tradicionales) y 0 desviación sobre el presupuesto planificado de $2.079.000 CLP."),
    ])

    fill(d, "2.3. Beneficios Directos para el Grupo Objetivo", [
        ("bullet", "Reducción de al menos un 45% en los tiempos de traslado perdidos por suspensiones comunicadas tardíamente."),
        ("bullet", "Protección de la seguridad física de 4.302 personas (4.120 alumnos y 182 docentes) frente a contingencias perimetrales."),
        ("bullet", "Notificación oficial certificada en menos de 2 segundos, antes de que la comunidad inicie su traslado hacia la sede."),
        ("bullet", "Trazabilidad y no repudio institucional de cada decisión (Ley N° 21.663) mediante doble firma y auditoría inmutable."),
        ("bullet", "Participación activa de la comunidad con reportes geolocalizados verificados que alimentan el radar de riesgo."),
    ])

    # ================= SECCIÓN III =================
    fill(d, "3.1. Antecedentes y Descripción de la Problemática", [
        ("p", "La Sede Maipú de INACAP concentra a miles de estudiantes y docentes que dependen mayoritariamente del transporte público (Metro Línea 5 y buses RED por Av. Pajaritos y Vespucio Sur). Cuando ocurren contingencias en el entorno de la sede —lluvias intensas con anegamientos, protestas y cortes viales, accidentes graves en los ejes de acceso, o cortes de servicios comunales— la información se reúne hoy de manera manual y fragmentada: noticieros, aplicaciones meteorológicas genéricas y reportes informales por mensajería, sin umbrales automáticos ni una plataforma unificada de monitoreo del perímetro."),
        ("p", "La consecuencia directa es una comunicación reactiva: el análisis de la situación lo realiza Operaciones recopilando antecedentes dispersos y elevándolos a Dirección, proceso que en la práctica toma entre 45 y 60 minutos. Para cuando se emite el aviso de suspensión presencial o de paso a modalidad en línea, gran parte de la comunidad ya salió de su domicilio o se encuentra en tránsito, exponiéndose a anegamientos, desvíos y congestiones. El diagnóstico de la Unidad 1, elaborado con la técnica de los 5 porqués, los instrumentos de levantamiento y la observación en terreno, concluyó como causa raíz la ausencia de un sistema de alerta temprana multi-riesgo que conecte el estado del perímetro con un flujo de decisión escalonado y notifique oportunamente aprovechando la identificación institucional del usuario."),
        ("bullet", "Problema central: la comunidad se entera tarde de las contingencias del entorno porque el comunicado oficial se emite de forma reactiva, cuando la emergencia ya afecta las calles aledañas."),
        ("bullet", "Causa operativa: la información necesaria (precipitación hiperlocal, estado del transporte público y evidencia fotográfica del perímetro) se verifica manualmente y sin criterios cuantitativos comunes."),
        ("bullet", "Causa de plataforma: la aplicación institucional no cuenta con un módulo de alerta temprana que monitoree el perímetro de cada sede ni que segmente avisos usando la identidad ya registrada del usuario (RUT, rol y sede)."),
        ("p", "El enunciado del desafío es, por tanto, anticipar en lugar de reaccionar: monitorear de forma continua los cinco pilares del entorno (lluvia, protestas, accidentes, alertas oficiales y reportes de la comunidad), presentarlos en un semáforo único con reglas explícitas y respaldar la decisión institucional con un flujo de doble control, de modo que el aviso llegue antes de que la comunidad inicie su traslado."),
    ])

    fill(d, "3.2. Caracterización del Grupo Objetivo (Tamaño, Perfil y Localidad)", [
        ("p", "El grupo objetivo corresponde a la comunidad de INACAP Sede Maipú, integrada por 4.302 personas: 4.120 estudiantes y 182 docentes, según la caracterización levantada en la Unidad 1. Todos sus integrantes ya poseen identidad institucional en la aplicación de INACAP (RUT, rol y sede), lo que permite segmentar la información por sede y rol sin registros adicionales ni almacenamiento de credenciales sensibles."),
        ("bullet", "Estudiantes: principal grupo afectado por las contingencias del entorno; reciben las alertas de su sede, confirman su modalidad de clases y pueden reportar incidentes en terreno con evidencia fotográfica geolocalizada."),
        ("bullet", "Docentes: requieren confirmación oportuna de la modalidad de sus asignaturas y del estado de los accesos a la sede."),
        ("bullet", "Administrador de Operaciones de Sede: monitorea el semáforo multi-riesgo, revisa la evidencia y formula la determinación operativa (primer botón del flujo de doble control)."),
        ("bullet", "Vicerrector de Sede: autoridad que visa la determinación y autoriza la difusión masiva (segundo botón, con autenticación biométrica)."),
        ("p", "En cuanto a la localidad, la sede se ubica en la comuna de Maipú, en el poniente del Gran Santiago, con accesos críticos por Av. Pajaritos, la estación Metro Santiago Bueras (Línea 5), la Autopista Vespucio Sur y Camino a Melipilla; la observación en terreno identificó como puntos críticos el eje Pajaritos con Esquina Blanca, el paradero RED asociado al intermodal de Metro Bueras y el acceso poniente de la sede. Según la encuesta de la Unidad 1 (muestra de 120 estudiantes y 15 docentes), el 87 % de la comunidad depende del transporte público, el 68 % tarda más de 45 minutos en llegar a la sede y el 92 % declara haberse enterado de una suspensión o anegamiento grave cuando ya estaba en tránsito, cifras que dimensionan el impacto de una alerta temprana oportuna."),
    ])

    # ================= SECCIÓN IV =================
    fill(d, "4.1. Análisis de Necesidades Identificadas", [
        ("p", "Del diagnóstico de la Unidad 1 se desprenden cinco necesidades, priorizadas con el método MoSCoW según su impacto en la continuidad operativa de la sede. La primera es un monitoreo unificado y continuo del perímetro: hoy la información de lluvia, transporte, tránsito y servicios comunales llega por canales separados y sin umbrales comunes, por lo que la solución debe consolidar los cinco pilares en un semáforo único con reglas explícitas (RF02 y RF03, Must Have). La segunda es decidir con evidencia cuantitativa y en menos de un minuto: la entrevista a Operaciones identificó como indicadores mínimos la precipitación por hora (sobre 5 mm/h el colector de Av. Pajaritos colapsa), el estado del transporte público en Metro Santiago Bueras y la evidencia fotográfica real del perímetro."),
        ("bullet", "Necesidad de aviso anticipado: el 92 % de la comunidad encuestada declara haberse enterado de una suspensión o anegamiento grave ya en tránsito, y el 98 % considera altamente prioritario recibir la alerta en la aplicación institucional con al menos dos horas de anticipación (RF06)."),
        ("bullet", "Necesidad de gobernanza: ninguna suspensión puede despacharse de forma unilateral; se requiere la determinación del Administrador de Sede y la visación del Vicerrector (doble control o Four-Eyes Principle, RF04 y RF05), con registro auditable de cada decisión (RF09)."),
        ("bullet", "Necesidad de evidencia en terreno verificada: el 81 % de los estudiantes se declara dispuesto a reportar con fotografía si la aplicación anonimiza sus datos y rostros, lo que exige validación comunitaria y anonimización automática (RF07 y RF08, y la verificación por IA del Pilar 5)."),
        ("p", "Estas necesidades se enmarcan en las buenas prácticas de gestión de incidentes y continuidad del negocio (ITIL 4 e ISO 22301): las contingencias del perímetro se tratan como incidentes de impacto mayor sobre la continuidad del servicio educativo, y la respuesta prevista es la conmutación oportuna a modalidad en línea, evitando que la comunidad se exponga en el traslado."),
    ])

    fill(d, "4.2. Pertinencia y Viabilidad de la Solución Propuesta", [
        ("p", "La propuesta es pertinente porque ataca directamente la causa raíz diagnosticada —ausencia de monitoreo unificado, de criterio cuantitativo común y de canal preventivo— y es viable en los planos técnico, económico y operacional. En el plano técnico, las fuentes requeridas son accesibles sin costo de licenciamiento: la API meteorológica Open-Meteo, el sistema GDACS de alertas internacionales, los RSS de noticias y los comunicados oficiales; la persistencia combina PostgreSQL relacional con JSONB para los payloads crudos, y el despliegue en contenedores Docker sobre un servidor privado virtual ya opera con capturas reales cada 5 minutos (clima) y ciclos horarios de fuentes oficiales. Se evaluaron alternativas descartadas por inviables en el plazo, como la API de ReliefWeb, que exige una clave de aplicación aprobada por su proveedor."),
        ("bullet", "Viabilidad económica: el costo valorizado del proyecto asciende a $1.890.000 CLP y el presupuesto total a $2.079.000 CLP incluida una reserva de contingencia del 10 %, con $0 de desembolso externo en licencias mediante capas gratuitas y equipamiento propio (Unidad 1)."),
        ("bullet", "Viabilidad de esfuerzo: con ingeniería de software aumentada, el trabajo neto se estima en 108 horas-hombre frente a 168 del desarrollo tradicional (−35,7 %), ejecutable dentro de las 9 semanas del calendario académico."),
        ("bullet", "Supuestos: los usuarios cuentan con teléfono móvil e internet; la identidad institucional ya registra RUT, rol y sede; y las APIs públicas mantienen disponibilidad, escenario cubierto con estados «Sin datos» explícitos y nunca un Verde por defecto."),
        ("p", "Las restricciones se asumen explícitamente: no se intervienen los servidores productivos centrales de la institución —la solución se construye desacoplada y lista para homologación—, y el tratamiento de imágenes de la comunidad cumple la normativa de protección de datos (Ley 21.719): metadatos EXIF eliminados, rostros y patentes difuminados por IA y publicación solo de reportes verificados. Con ello, la solución es proporcional al problema, financieramente viable sin licencias y operacionalmente gobernable por la autoridad de sede."),
    ])

    # ================= SECCIÓN V · 5.1.2 a 5.2.4 =================
    fill(d, "5.1.2. Diseño de Interfaces (Wireframes, Bocetos y Evaluación de Usabilidad)", [
        ("p", "El diseño de interfaces, desarrollado en la Unidad 2, se estructura en tres vistas móviles según rol, alineadas con los flujos de decisión del sistema. La primera es la consola del Administrador de Sede: muestra el semáforo de los cinco pilares con su nivel y motivo, el detalle de señales recientes y el 1.° Botón de Determinación Operativa. La segunda es el «Modo Dirección» del Vicerrector de Sede: resume el impacto estimado de la medida y concentra el 2.° Botón de Autorización, protegido con biometría. La tercera es la vista de estudiantes y docentes: alerta certificada cuando existe, feed comunitario filtrable por categoría y acceso al reporte de incidentes con fotografía."),
        ("bullet", "Consistencia semántica: el color nunca va solo; cada estado del semáforo se acompaña de su etiqueta textual (Verde, Amarilla, Roja, Sin datos) y de la razón del nivel, para decisión informada en segundos."),
        ("bullet", "Eficiencia de interacción: ambos flujos críticos (determinar y autorizar) se completan en un máximo de dos toques desde la recepción, según el criterio de usabilidad definido en la Unidad 1."),
        ("bullet", "Evaluación de usabilidad por recorrido: cada vista se validó contra sus historias de usuario (HDU-01 a HDU-07) verificando reconocimiento del estado, prevención de falsas alarmas y claridad del siguiente paso."),
    ])

    fill(d, "5.1.3. Implementación de Interfaces (Tecnologías Frontend y Accesibilidad)", [
        ("p", "Las interfaces se implementaron como prototipos web navegables de laboratorio construidos con HTML, CSS y JavaScript, que reproducen fielmente el diseño de la Unidad 2 y permiten validar en pantalla la lógica completa de cada pilar del semáforo (controles de escenario, círculo de estado, motivos y reglas aplicadas). Estos prototipos son herramientas de laboratorio y validación: la aplicación de destino para el usuario final es Android (Kotlin, en Android Studio), conforme a la arquitectura definida y a la instrucción docente de la asignatura, reutilizando los mismos estados, textos y reglas ya validados."),
        ("bullet", "Accesibilidad: contraste suficiente entre fondo y texto en los cuatro estados del semáforo, información redundante al color (etiqueta textual), controles alcanzables con el pulgar a una mano y diseño adaptable desde 375 px de ancho."),
        ("bullet", "Trazabilidad visual: cada prototipo declara su regla y sus umbrales en la misma pantalla, de modo que lo que ve el evaluador es exactamente la función pura que ejecuta el servidor."),
    ])

    fill(d, "5.1.4. Pruebas con Usuarios Simulados e Iteración del Diseño", [
        ("p", "La validación con usuarios se ejecutó mediante recorridos simulados por rol, construidos desde los criterios de aceptación en formato Gherkin de la Unidad 1: un estudiante que ingresa con su identidad institucional y ve solo su sede; un Administrador que recibe una prealerta Amarilla/Roja y debe revisar el detalle antes de elevar; un Vicerrector que visa o rechaza la solicitud; y un alumno que reporta un incidente con fotografía. Sobre esos recorridos se ejercitaron además los casos borde del semáforo (valores exactamente en los umbrales, señales que expiran a las 3 horas y fuentes caídas que deben mostrar «Sin datos»)."),
        ("bullet", "Iteración aplicada 1: se agregó el estado «Sin datos» como nivel visible y diferenciado, tras detectar que una fuente caída podía leerse como «todo normal»."),
        ("bullet", "Iteración aplicada 2: cada nivel del semáforo muestra siempre su motivo en lenguaje directo, para que la revisión del Botón 1 no dependa de interpretar códigos."),
        ("bullet", "Iteración aplicada 3: la fotografía de reporte exige captura en la aplicación, distancia GPS registrada y anonimización previa (rostros y patentes difuminados), iteración recogida de la revisión de privacidad del Pilar 5."),
    ])

    fill(d, "5.2.1. Análisis de Datos y Diseño del Modelo (Entidad-Relación / Esquemas JSON)", [
        ("p", "El modelo de datos proviene del diseño de la Unidad 2 (esquema PostgreSQL normalizado en 3FN con extensiones JSONB) y su núcleo operativo ya se encuentra desplegado en el servidor: la tabla «capturas» almacena las muestras meteorológicas con su payload crudo completo en JSONB; «noticias» persiste cada señal de los Pilares 2 y 3 con titular, enlace único, fechas, marcas de coincidencia de lugar/evento y su JSONB de origen; «alertas_oficiales» guarda los eventos GDACS y SENAPRED con nivel, país, vigencia y JSONB; «reportes_colaborativos» registra la evidencia de la comunidad con GPS, distancia a la sede, votos, estados de validación y el detalle JSONB de la verificación por IA; y las tablas «evaluaciones_pilar1» a «evaluaciones_pilar5» constituyen el historial auditable de cada ciclo del semáforo."),
        ("bullet", "Criterio de diseño híbrido: lo relacional resuelve integridad y consultas históricas; lo documental (JSONB) preserva el payload original de cada fuente sin perder información ante cambios de esquema de terceros."),
        ("bullet", "El esquema completo de la Unidad 2 (usuarios RBAC, auditoría inmutable, telemetría push) se encuentra versionado en el repositorio y se aplica por etapas, a medida que se conectan la API y la aplicación."),
    ])

    fill(d, "5.2.2. Elección de Tecnologías (SGBD e Infraestructura en la Nube)", [
        ("p", "Se eligió PostgreSQL 16 como único motor de datos de esta etapa por su capacidad relacional con JSONB, su licencia abierta y su operación estable en contenedores con recursos acotados. La infraestructura es un servidor privado virtual administrado con Docker Compose en una red aislada: la base de datos no publica puertos al exterior y solo es alcanzable desde los contenedores capturadores de la misma red, separados a su vez de otros servicios preexistentes del servidor. El diseño de la Unidad 2 contemplaba además almacenes complementarios para votos en memoria y un índice geoespacial (arquitectura políglota); en la etapa actual esa lógica se consolida en PostgreSQL con tablas de votos y estados, quedando la extensión políglota como evolución posterior documentada."),
    ])

    fill(d, "5.2.3. Implementación de la Base de Datos e Integridad Referencial", [
        ("p", "La implementación prioriza la integridad por construcción: claves primarias en todas las tablas, unicidad de enlace en noticias y de clave en alertas oficiales (deduplicación por inserción), restricciones CHECK sobre categorías y estados de los reportes colaborativos, y valores por defecto seguros (una imagen no anonimizada o no aprobada por IA nunca suma al semáforo). El esquema se aplica de forma idempotente en cada ciclo de captura (CREATE TABLE IF NOT EXISTS y ALTER TABLE IF NOT EXISTS), lo que permitióversionar la evolución del modelo —incluidas las columnas de verificación por IA del Pilar 5— sin tiempos de detención ni pérdida de datos."),
        ("bullet", "Respaldo: se utiliza la herramienta nativa de volcado (pg_dump) sobre el volumen persistente del contenedor; el procedimiento queda documentado en la bitácora de despliegue."),
        ("bullet", "Evidencia de escala actual: cientos de noticias y eventos oficiales capturados con deduplicación activa, más el historial completo de evaluaciones por ciclo de 5 minutos."),
    ])

    fill(d, "5.2.4. Optimización de Consultas, Pruebas de Carga y Seguridad", [
        ("p", "Las consultas del motor están orientadas por índices B-Tree sobre las claves temporales (muestras, publicaciones, capturas oficiales y fechas de reportes), y las evaluaciones se resuelven con agregaciones condicionales sobre ventanas acotadas (2–3 horas para señales, 24 horas para lluvia), evitando barridos completos en cada ciclo. La deduplicación por clave única mantiene el crecimiento controlado aun con fuentes que republican el mismo contenido. La carga actual es baja y no justificó aún particionamiento ni réplicas; se declara como paso siguiente si los ciclos de captura aumentan su frecuencia."),
        ("bullet", "Seguridad de acceso: credenciales solo por variables de entorno en el servidor (archivo con permisos restrictivos, nunca versionado), consultas parametrizadas contra inyección SQL y red interna sin puertos públicos."),
        ("bullet", "Seguridad física y lógica del despliegue: contenedores con reinicio automático, rotación de registros acotada y aislamiento total respecto de otros servicios del servidor huésped."),
    ])

    # ================= SECCIÓN V · 5.3 y 5.4 =================
    fill(d, "5.3.1. Preparación del Entorno de Desarrollo (IDE y Control de Versiones Git)", [
        ("p", "El trabajo se desarrolló con control de versiones Git y publicación continua en el repositorio GitHub del proyecto, que constituye la fuente única de verdad del código, la documentación de despliegue y la evidencia auditable de cada avance (todo cambio funcional se versiona con un mensaje descriptivo y se respalda de inmediato). El entorno de servidor utiliza Python 3.12 con el controlador PostgreSQL psycopg3 dentro de contenedores Docker; el entorno de interfaces emplea HTML, CSS y JavaScript para los prototipos de laboratorio, y el entorno de desarrollo de la aplicación de destino es Android Studio (Kotlin), conforme a la arquitectura aprobada. Cada hito (los cinco pilares, la base de datos y cada sección del informe) quedó registrado como commit verificable en el repositorio."),
    ])

    fill(d, "5.3.2. Implementación de Módulos (Patrones de Diseño y Estándares de Código)", [
        ("p", "La construcción siguió la arquitectura de microservicios de la Unidad 2, implementando en esta etapa el MS-02 de Ingesta y Monitoreo Multi-Riesgo como servicios capturadores desacoplados: un capturador meteorológico cada 5 minutos, un capturador de noticias cada 15 minutos (Pilares 2 y 3) y un capturador oficial horario (Pilar 4), todos escribiendo en PostgreSQL con su payload crudo en JSONB. Sobre esa base corre el motor del semáforo, estructurado con funciones puras por pilar (evaluar_pilar1 a evaluar_pilar5) que reciben los indicadores ya consultados y retornan nivel y motivo, patrón Estrategia que permite probar cada regla de forma aislada y reutilizarla idéntica en los simuladores de laboratorio."),
        ("bullet", "Separación captura/evaluación: los capturadores solo persisten evidencia; el motor solo decide. Cada ciclo graba su evaluación en el historial, con lo que el semáforo es auditable en el tiempo."),
        ("bullet", "Patrón Adaptador en las fuentes: Open-Meteo, GDACS, SENAPRED y RSS de noticias se normalizan a un esquema común antes de persistir, absorbiendo sus diferencias sin contaminar la lógica de negocio."),
        ("bullet", "Código de referencia de la Unidad 2 preservado y probado en el repositorio para los microservicios restantes (autenticación RBAC, motor de Doble Botón, reportes colaborativos), que se conectan en la etapa de aplicación; sus claves de demostración se retiran al implementar la API real."),
    ])

    fill(d, "5.3.3. Consideraciones de Seguridad (Autenticación, Autorización y Encriptación)", [
        ("p", "La seguridad se aplicó por capas desde el primer despliegue. En el servidor: credenciales únicamente por variables de entorno en un archivo de acceso restringido y nunca versionado; base de datos sin puertos públicos, alcanzable solo desde la red interna de contenedores; consultas parametrizadas contra inyección SQL; y actualización automática de los esquemas sin exponer servicios. En el diseño de aplicación se mantiene lo especificado en la Unidad 2: autenticación institucional con segmentación por roles (RBAC), segundo botón con autenticación biométrica y bitácora de decisiones con encadenamiento criptográfico (SHA-256) bajo la Ley 21.663 de Ciberseguridad."),
        ("bullet", "Privacidad de la comunidad (Ley 21.719): las fotografías de reporte se publican solo tras eliminar los metadatos EXIF y difuminar rostros y placas patentes con IA; el motor exige además la aprobación de la verificación de IA para contar cualquier reporte."),
        ("bullet", "Principio de mínimo privilegio: ningún servicio del proyecto comparte red, volumen ni credenciales con otros procesos del servidor huésped."),
    ])

    fill(d, "5.3.4. Colaboración en Equipo y Metodología Ágil (Scrum / Kanban)", [
        ("p", "Siguiendo el criterio metodológico de la asignatura, el proyecto se gestionó íntegramente con Kanban en GitHub Projects (tablero del Proyecto N.° 3, columnas Por hacer, Haciendo y Terminado). Cada tarea —incluidas las cerradas el mismo día de su ejecución— cuenta con su tarjeta e issue asociado, con objetivo, checklist verificable y comentario de evidencia que enlaza el commit correspondiente. El flujo de trabajo por pilar fue uniforme: análisis de fuentes reales, regla aprobada, simulador de laboratorio, implementación en el servidor, verificación con datos reales, documentación y cierre de tarjeta, de modo que el avance del tablero es una representación fiel del repositorio y viceversa."),
    ])

    fill(d, "5.4.1. Preparación del Entorno de Producción (Servidores, Contenedores o Nube)", [
        ("p", "El entorno productivo de esta etapa es un servidor privado virtual existente, sobre el cual se desplegó un proyecto Docker completamente aislado (red, volumen y credenciales propios, sin tocar los servicios preexistentes del servidor). La composición consta de cuatro contenedores con reinicio automático: la base PostgreSQL 16 con volumen persistente y chequeo de salud; el capturador de clima y motor del semáforo; el capturador de noticias; y el capturador oficial horario. Todo el despliegue es reproducible desde el archivo de composición versionado en el repositorio, y la documentación de despliegue registra comandos de instalación, verificación, respaldo y operación diaria."),
    ])

    fill(d, "5.4.2. Despliegue Inicial, Monitoreo, Logs y Validación", [
        ("p", "El despliegue inicial se validó con datos reales de punta a punta: captura meteorológica cada 5 minutos con deduplicación por marca de tiempo, 488 noticias de señales acumuladas por los Pilares 2 y 3, 191 eventos oficiales GDACS en la primera corrida horaria, y evaluaciones automáticas de los cinco pilares en cada ciclo, visibles en los registros del contenedor («SEMAFORO P1…P5») y en las tablas de historial. El monitoreo operativo consiste en la revisión de registros con rotación acotada (10 MB por archivo), el estado de salud de los contenedores y consultas de verificación sobre conteos y último nivel de cada pilar; ante una falla de fuente externa, el sistema degrada a «Sin datos» según la regla de cada pilar en lugar de afirmar un Verde incorrecto."),
        ("bullet", "Validación de aislamiento: la base de datos no publica puertos y los contenedores del proyecto no comparten red con el resto del servidor."),
        ("bullet", "Respaldo: procedimiento documentado de volcado periódico de la base; la recuperación se probaría desde ese volcado en caso de contingencia."),
    ])

    fill(d, "5.4.3. Plan de Pruebas y Diseño de Protocolos (Casos de Uso, Scripts y Métricas)", [
        ("p", "El plan de pruebas combina tres niveles. Primero, pruebas unitarias sobre las funciones puras de cada pilar, ejecutadas en el contenedor productivo con casos de borde en los umbrales exactos: 8 casos para lluvia, 6 para protestas, 7 para accidentes, 7 para alertas oficiales y 7 para reportes de alumnos, todos superados, incluidos los estados «Sin datos» por antigüedad de fuente. Segundo, pruebas de integración con datos reales: la señal de accidente real de Av. Pajaritos con Las Parcelas (11 de diciembre) fue detectada por dos medios y expiró correctamente de la ventana de 3 horas; la verificación oficial GDACS confirmó cero eventos relevantes en Chile para el primer ciclo. Tercero, prueba transaccional de la agrupación de reportes: con inserción y reversión (rollback) se comprobó que tres alumnos válidos forman grupo y que un reporte sin anonimizar queda fuera del conteo, sin dejar datos de prueba en la base."),
        ("bullet", "Métrica de aceptación de reglas: 100 % de los casos de borde definidos por regla superados antes de desplegar cada motor."),
        ("bullet", "Protocolo de simuladores de laboratorio: cada pilar cuenta con un prototipo navegable cuyos escenarios y presets reproducen los mismos casos de prueba, utilizable como protocolo de demostración en la defensa."),
    ])

    # ================= SECCIÓN VI =================
    fill(d, "6.1. Línea de Tiempo e Hitos Principales", [
        ("p", "El proyecto se planificó en 9 semanas (del 22 de octubre al 24 de diciembre de 2026, 63 días corridos), en correspondencia con las tres unidades formativas de la asignatura. La Unidad 1 estableció el diagnóstico de causa raíz y el levantamiento de requerimientos; la Unidad 2 definió la arquitectura de microservicios, el modelo de datos y los prototipos de interfaz; y la Unidad 3 ejecuta la implementación real del núcleo del sistema (captura de datos, motores del semáforo y persistencia), sus pruebas y este informe de cierre."),
        ("bullet", "Hito 1 (Semana 1): configuración del tablero Kanban, diagnóstico con los 5 porqués y antecedentes. Estado: terminado."),
        ("bullet", "Hito 2 (Semana 2): levantamiento de datos, historias de usuario y matriz de trazabilidad; entrega de la Evaluación Sumativa 01. Estado: terminado (nota 5,4)."),
        ("bullet", "Hito 3 (Semana 4): diseño de arquitectura, modelo de datos SQL y diseño de interfaces; entrega de la Evaluación Sumativa 02. Estado: terminado (nota 6,4)."),
        ("bullet", "Hito 4 (Semanas 7–8): implementación y despliegue del núcleo (capturadores, base de datos y motores de los cinco pilares en el servidor) y su verificación con datos reales. Estado: terminado en esta etapa."),
        ("bullet", "Hito 5 (Semana 9): informe final de la Evaluación Sumativa 03, tablero Kanban cerrado y defensa del proyecto (Evaluación Sumativa 04). Estado: en curso."),
    ])

    fill(d, "6.2. Cronograma Detallado de Tareas (Inicio, Duración y Finalización)", [
        ("p", "El cronograma detalla las fases comprometidas en la planificación de la Unidad 1 y su estado real de ejecución a la fecha de este informe:"),
        ("bullet", "Fase 1 — Definición y diagnóstico de causa raíz (22/10/2026–29/10/2026, 7 días): tablero Kanban y técnica de los 5 porqués. Terminada."),
        ("bullet", "Fase 2 — Levantamiento de requerimientos y datos (30/10/2026–05/11/2026, 7 días): entrevistas, encuesta y observación en terreno. Terminada."),
        ("bullet", "Fase 3 — Especificación de necesidades y prototipado del flujo (06/11/2026–19/11/2026, 14 días): historias de usuario HDU-01 a HDU-07, requerimientos RF/RNF y mockups. Terminada."),
        ("bullet", "Fase 4 — Diseño de arquitectura e interfaces (20/11/2026–03/12/2026, 14 días): vistas 4+1, modelo entidad-relación, wireframes y simulador de referencia. Terminada."),
        ("bullet", "Fase 5 — Implementación, verificación técnica y simulacros (04/12/2026–17/12/2026, 14 días): despliegue Docker en el servidor, captura real de los cinco pilares, motores evaluados cada 5 minutos y pruebas unitarias e integración. En curso según cronograma."),
        ("bullet", "Fase 6 — Consolidación y cierre (18/12/2026–24/12/2026, 7 días): informe final, cierre del tablero y defensa. En curso."),
    ])

    fill(d, "6.3. Matriz de División de Responsabilidades y Deberes del Equipo", [
        ("p", "El proyecto es unipersonal (Grupo G08): el estudiante Alexis Ferrada Pérez concentra la totalidad de las responsabilidades y las distribuye por fase, con trazabilidad en el tablero Kanban. En la Unidad 1 actuó como analista (diagnóstico y requerimientos); en la Unidad 2 como arquitecto (diseño 4+1, modelo de datos e interfaces); y en la Unidad 3 como desarrollador, administrador de base de datos, responsable de QA y documentador, registrando cada tarea en el tablero con su evidencia enlazada al repositorio. La supervisión académica corresponde al Docente Evaluador, Manuel Esteban Rojas Villarroel, y la contraparte operativa de referencia es la Administración de Operaciones de la sede, cuyos criterios fueron recogidos mediante los instrumentos de levantamiento de la Unidad 1."),
    ])

    # ================= SECCIÓN VII =================
    fill(d, "7.1. Descripción de Productos y Servicios Entregados", [
        ("p", "Como resultado de la Unidad 3 se entrega un núcleo funcional y verificable del sistema Alerta Sede, operando con datos reales en un servidor privado virtual: (1) tres servicios capturadores desacoplados —meteorología cada 5 minutos, noticias de señales cada 15 minutos y fuentes oficiales cada hora— que persisten en PostgreSQL con su payload crudo en JSONB; (2) el motor del semáforo con las reglas aprobadas de los cinco pilares, evaluando y registrando cada ciclo; (3) la base de datos operativa con las tablas de capturas, noticias, alertas oficiales, reportes colaborativos (con verificación por IA) y el historial de evaluaciones; (4) los prototipos navegables de laboratorio de cada pilar, que reproducen exactamente las funciones del servidor; y (5) la documentación técnica completa en el repositorio (bitácora de despliegue, análisis por pilar, inventario de microservicios y este informe)."),
        ("p", "Se declara explícitamente como etapa siguiente la conexión de la aplicación móvil Android (Kotlin) y del Worker de Cloudflare con IA de visión, sobre la misma base de datos y las mismas reglas ya probadas; ningún componente de esa etapa se declara operativo antes de estarlo."),
    ])

    # ================= SECCIÓN VIII =================
    fill(d, "Anexo A: Documentación de Respaldo y Evidencias", [
        ("bullet", "Bitácora de despliegue en el servidor (arquitectura Docker, comandos de operación, verificación, riesgos y mapeo a rúbrica): docs/u3/DOCUMENTACION_DESPLIEGUE_VPS.md."),
        ("bullet", "Análisis y regla aprobada por pilar, con fuentes reales probadas: docs/u3/PILAR1_LLUVIA_ANALISIS.md, PILAR2_PROTESTAS_ANALISIS.md, PILAR3_ACCIDENTES_ANALISIS.md, PILAR4_NOTICIAS_ANALISIS.md y PILAR5_REPORTES_ANALISIS.md."),
        ("bullet", "Diseño de verificación de fotografías con IA y su conexión con Cloudflare Workers AI: docs/u3/PILAR5_IA_VERIFICACION.md."),
        ("bullet", "Inventario de microservicios MS-01 a MS-05 con su estado real de implementación: docs/u3/INVENTARIO_MICROSERVICIOS.md."),
        ("bullet", "Simuladores de laboratorio de los cinco pilares: docs/u3/lab/ (herramientas de validación, no parte del entregable)."),
        ("bullet", "Tablero Kanban del proyecto (GitHub Projects N.° 3) con una tarjeta y evidencia por tarea, y el repositorio completo de código y documentos en GitHub."),
    ])

    insert_after_text(
        d,
        "Anexo B: Registro de Asesorías y Seguimiento Docente",
        [
            ("bullet", "Unidad 2: seguimiento metodológico del Docente Evaluador (Prof. Manuel Esteban Rojas Villarroel) para la estructura del diseño arquitectónico 4+1, el modelo de datos y la fidelidad de los prototipos respecto del diagnóstico."),
            ("bullet", "Unidad 3: revisión del avance contra el tablero Kanban (tarjetas e issues con evidencia enlazada a commits) y directriz de consistencia entre lo declarado en el informe y el producto construido, en particular la plataforma móvil Android."),
            ("bullet", "Seguimiento continuo: cada sesión de trabajo quedó representada como tarjeta del tablero con checklist verificable, de modo que el registro de asesorías es auditable directamente desde el repositorio."),
        ],
        "Registro de seguimiento metodológico",
        "Anexo B",
    )

    # ================= PILAR 1 (regla del semáforo de lluvia) =================
    fill(d, "5.1.1. Análisis de Requerimientos Funcionales, No Funcionales y Usuarios Finales", [
        ("p", "Regla del semáforo — Pilar 1 (Lluvia): el pilar se evalúa con el Modelo «2 relojes»: AHORA (intensidad de precipitación, mm/h) y HOY (acumulado de las últimas 24 horas, mm). El pilar toma el peor nivel de ambos relojes. Verde si la intensidad es menor a 5 mm/h y el acumulado es menor a 20 mm."),
        ("bullet", "🟡 Amarilla: intensidad mayor a 5 mm/h o acumulado 24 h igual o mayor a 20 mm (el Administrador de Sede revisa el detalle de los 5 pilares)."),
        ("bullet", "🔴 Roja: intensidad igual o mayor a 12 mm/h o acumulado 24 h igual o mayor a 40 mm (umbral de la HDU-02 de la Unidad 1)."),
        ("bullet", "⚪ Sin datos: si la última muestra supera los 30 minutos, el pilar se muestra «Sin datos» y nunca Verde por defecto."),
        ("p", "La intensidad se calcula desde la precipitación de los últimos 15 minutos entregada por la API Open-Meteo (valor × 4 ≈ mm/h). La precipitación corresponde a salida de modelo meteorológico, no a un pluviómetro en la sede; el anegamiento real se corrobora con alertas oficiales (Pilar 4) y reportes en terreno (Pilar 5). El semáforo nunca suspende por sí solo: genera prealerta para revisión y decisión humana (Botón 1)."),
    ])

    # ================= PILAR 2 (regla del semáforo de protestas) =================
    insert_after_text(
        d,
        "La intensidad se calcula desde la precipitación",
        [
            ("p", "Regla del semáforo — Pilar 2 (Protestas y manifestaciones): este pilar es una señal corroborada, no un sensor, porque no existe una API oficial gratuita de manifestaciones. Se evalúan las señales de las últimas 3 horas en los lugares críticos (Av. Pajaritos, Metro Santiago Bueras y Plaza de Maipú, radio de 1,5 km de la sede):"),
            ("bullet", "🟢 Verde: sin señales recientes en lugares críticos."),
            ("bullet", "🟡 Amarilla: una señal creíble — noticia reciente (máximo 2 h) con lugar y evento, o al menos 3 alumnos distintos reportando el mismo incidente agrupado (Pilar 5)."),
            ("bullet", "🔴 Roja: señal confirmada — dos fuentes independientes (noticia más reportes agrupados) o corte confirmado por Operaciones en terreno."),
            ("bullet", "⚪ Sin datos: la fuente de noticias lleva más de 60 minutos sin responder; las noticias fuera de la ventana se ignoran."),
            ("p", "Las señales provienen de noticias capturadas en el VPS (RSS filtrado por lugar, evento y frescura, almacenado en JSONB) y se corroboran con reportes de alumnos y validación de Operaciones. El nivel del pilar no suspende por sí solo: genera una prealerta para revisión y decisión humana mediante el Botón 1."),
        ],
        "Pilar 2 (Protestas y manifestaciones)",
        "Pilar 2",
    )

    # ================= PILAR 3 (regla del semáforo de accidentes) =================
    insert_after_text(
        d,
        "Las señales provienen de noticias capturadas en el VPS",
        [
            ("p", "Regla del semáforo — Pilar 3 (Accidentes viales): al igual que el Pilar 2, es una señal corroborada sobre los ejes críticos de acceso a la sede (Autopista Vespucio Sur, Av. Pajaritos y Camino a Melipilla), con ventana de 3 horas y noticias consideradas recientes hasta 2 horas desde su publicación:"),
            ("bullet", "🟢 Verde: sin accidentes recientes en ejes críticos."),
            ("bullet", "🟡 Amarilla: una señal — noticia reciente de accidente con lugar y evento, o al menos 3 alumnos distintos reportando el mismo accidente agrupado (Pilar 5)."),
            ("bullet", "🔴 Roja: señal confirmada — dos medios distintos publican el mismo accidente, o noticia reciente más reportes agrupados, o pista cortada/congestión extrema confirmada por Operaciones."),
            ("bullet", "⚪ Sin datos: la fuente de noticias lleva más de 60 minutos sin responder; los accidentes fuera de la ventana se ignoran."),
            ("p", "La separación entre los Pilares 2 y 3 se realiza por la consulta de origen de cada noticia capturada, evitando el doble conteo de un mismo titular. El nivel del pilar no suspende por sí solo: genera una prealerta para revisión y decisión humana mediante el Botón 1."),
        ],
        "Pilar 3 (Accidentes viales)",
        "Pilar 3",
    )

    # ================= PILAR 4 (regla del semáforo de alertas oficiales) =================
    insert_after_text(
        d,
        "La separación entre los Pilares 2 y 3 se realiza",
        [
            ("p", "Regla del semáforo — Pilar 4 (Noticias y alertas oficiales): a diferencia de los Pilares 2 y 3, este pilar representa a la autoridad competente, por lo que no requiere corroboración. Se alimenta de una captura horaria en el VPS desde el sistema GDACS (sin clave) y desde SENAPRED, con ingreso manual validado por Operaciones cuando la extracción automática no es concluyente:"),
            ("bullet", "🟢 Verde: sin alerta oficial vigente relevante para la sede."),
            ("bullet", "🟡 Amarilla: Alerta Amarilla comunal de SENAPRED vigente, evento GDACS naranja/rojo en Chile con relevancia para la Región Metropolitana, o corte masivo de suministro (Enel/SMAPA) confirmado en el sector de la sede."),
            ("bullet", "🔴 Roja: Alerta Roja comunal de SENAPRED (directa y sin corroborar, criterio de diseño de la Unidad 2)."),
            ("bullet", "⚪ Sin datos: el capturador oficial lleva más de 120 minutos sin responder; nunca se afirma Verde por defecto."),
            ("p", "La alerta oficial rige hasta que la autoridad la levanta, no por el transcurso de horas. Se evaluó la API de ReliefWeb, descartada para este plazo por exigir una clave de aplicación aprobada; GDACS cubre la misma función sin clave. El nivel del Pilar 4 no suspende por sí solo: genera una prealerta prioritaria para revisión mediante el Botón 1."),
        ],
        "Pilar 4 (Noticias y alertas oficiales)",
        "Pilar 4",
    )

    # ================= PILAR 5 (regla del semáforo de reportes de alumnos) =================
    insert_after_text(
        d,
        "La alerta oficial rige hasta que la autoridad la levanta",
        [
            ("p", "Regla del semáforo — Pilar 5 (Reportes de alumnos en terreno): este pilar captura la evidencia fotográfica geolocalizada de estudiantes en trayecto, con ventana de 3 horas. Antes de publicarse como evidencia, la fotografía pasa por una verificación con IA (Cloudflare Workers AI) que comprueba que fue tomada en el momento y lugar declarados, que su contenido coincide con la categoría reportada y que no es una imagen reutilizada; solo las aprobadas se almacenan anonimizadas y cuentan para el pilar. Cada reporte registra la distancia en metros desde el GPS de la fotografía hasta la sede (distancia_sede_m), elimina los metadatos EXIF y difumina con IA los rostros y las placas patentes antes de su publicación, conforme a la Ley 21.719 de Protección de Datos Personales, que trata el rostro como dato biométrico sensible; un reporte sin anonimizar no suma a ningún grupo:"),
            ("bullet", "🟢 Verde: sin grupos de al menos 3 alumnos ni reportes verificados vigentes."),
            ("bullet", "🟡 Amarilla: al menos 3 alumnos distintos reportan el mismo incidente agrupado (misma categoría y lugar, dentro de 3 horas, con fotografía válida)."),
            ("bullet", "🔴 Roja: al menos un reporte verificado por la comunidad, con 5 o más votos netos de usuarios distintos (flujo CU-06 de la Unidad 2)."),
            ("bullet", "⚪ Sin datos: la API de reportes lleva más de 60 minutos sin heartbeat. Los reportes descartados por la comunidad (3 votos negativos netos) no cuentan."),
            ("p", "El conteo de alumnos agrupados alimenta la corroboración de los Pilares 2 y 3. En la etapa actual sin aplicación móvil desplegada, la tabla de reportes se encuentra sin registros y el conteo es cero, limitación declarada que se resuelve con la entrega de la aplicación Android. El nivel del pilar no suspende por sí solo: genera una prealerta para revisión mediante el Botón 1."),
        ],
        "Pilar 5 (Reportes de alumnos en terreno)",
        "Pilar 5",
    )

    # ================= LISTAS PRELIMINARES =================
    insert_after_text(
        d,
        "Lista de Figuras",
        [
            ("bullet", "Figura 1: Arquitectura de microservicios y vistas 4+1 del diseño (Unidad 2), reproducida en los anexos documentales del repositorio."),
            ("bullet", "Figura 2: Modelo de datos entidad-relación y esquema PostgreSQL/JSONB (Unidad 2 y Sección 5.2 de este informe)."),
            ("bullet", "Figura 3: Wireframes de las tres vistas por rol — Administrador de Sede, Vicerrector y comunidad (Sección 5.1.2)."),
        ],
        "Figura 1: Arquitectura de microservicios",
        "Lista de figuras",
    )
    insert_after_text(
        d,
        "Lista de Tablas",
        [
            ("bullet", "Tabla 1: Matriz de priorización de necesidades TI (MoSCoW) — Unidad 1."),
            ("bullet", "Tabla 2: Cronograma de hitos y fases del proyecto — Sección 6.2."),
            ("bullet", "Tabla 3: Inventario de tablas operativas del servidor y su contenido — Sección 5.2.1."),
        ],
        "Tabla 1: Matriz de priorización",
        "Lista de tablas",
    )
    insert_after_text(
        d,
        "Lista de Siglas y Acrónimos",
        [
            ("bullet", "TIHV43 — Proyecto Integrado (asignatura)."),
            ("bullet", "RBAC — Role-Based Access Control (control de acceso basado en roles)."),
            ("bullet", "GDACS — Global Disaster Alert and Coordination System."),
            ("bullet", "SENAPRED — Servicio Nacional de Prevención y Respuesta ante Desastres."),
            ("bullet", "RSS — Really Simple Syndication (formato de distribución de noticias)."),
            ("bullet", "JSONB — tipo binario JSON de PostgreSQL."),
            ("bullet", "VPS — servidor privado virtual."),
            ("bullet", "HH — horas-hombre."),
        ],
        "GDACS — Global Disaster Alert",
        "Lista de siglas",
    )

    # ================= 7.2 (reemplazo del texto de plantilla) =================
    for p in d.paragraphs:
        if p.text.strip().startswith("Acta de Proyecto, Planilla"):
            p.text = ("Repositorio GitHub del proyecto con el código fuente completo (capturadores, motor del semáforo, "
                      "esquemas SQL y configuración Docker), la bitácora de despliegue, los análisis por pilar, el inventario "
                      "de microservicios, los prototipos de laboratorio y esta documentación; tablero Kanban con la trazabilidad "
                      "de tareas y evidencia por commit.")
            print("  + 7.2 actualizado")
            break

    # ================= REFERENCIAS =================
    insert_after_text(
        d,
        "REFERENCIAS BIBLIOGRÁFICAS",
        [
            ("bullet", "Open-Meteo (sitio oficial y documentación de API): https://open-meteo.com"),
            ("bullet", "GDACS — Global Disaster Alert and Coordination System (feed RSS de eventos): https://www.gdacs.org"),
            ("bullet", "SENAPRED — Servicio Nacional de Prevención y Respuesta ante Desastres: https://www.senapred.gob.cl"),
            ("bullet", "ReliefWeb — API de información humanitaria (evaluada y descartada por exigir clave de aplicación aprobada): https://apidoc.reliefweb.int"),
            ("bullet", "PostgreSQL — documentación oficial (versión 16): https://www.postgresql.org/docs"),
            ("bullet", "Docker — documentación oficial de Compose: https://docs.docker.com/compose"),
            ("bullet", "Cloudflare — documentación de Workers AI (modelos de visión y detección): https://developers.cloudflare.com/workers-ai"),
            ("bullet", "Ley 21.719 de Protección de Datos Personales (Chile); Ley 21.663 Marco de Ciberseguridad (Chile); Ley 19.628 sobre protección de la vida privada (Chile)."),
            ("bullet", "ITIL 4 e ISO 22301:2019 (continuidad del negocio), marcos de referencia del diseño (Unidad 1)."),
        ],
        "Open-Meteo (sitio oficial",
        "Referencias",
    )

    d.save(DOC)
    fill_cover(DOC)
    print("Listo. Informe actualizado.")


if __name__ == "__main__":
    main()
