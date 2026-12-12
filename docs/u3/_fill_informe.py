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

    d.save(DOC)
    print("Listo. Informe actualizado.")


if __name__ == "__main__":
    main()
