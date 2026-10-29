import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def style_table(table, col_widths, header_bg="1F4E79", alt_bg="F2F5F8"):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_idx, row in enumerate(table.rows):
        is_header = (r_idx == 0)
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        if is_header:
            trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        
        for c_idx, cell in enumerate(row.cells):
            cell.width = col_widths[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
            if is_header:
                set_cell_background(cell, header_bg)
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(3)
                    p.paragraph_format.space_after = Pt(3)
                    for r in p.runs:
                        r.font.bold = True
                        r.font.color.rgb = RGBColor(255, 255, 255)
                        r.font.size = Pt(9.5)
            else:
                bg = alt_bg if r_idx % 2 == 1 else "FFFFFF"
                set_cell_background(cell, bg)
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(2)
                    p.paragraph_format.space_after = Pt(2)
                    for r in p.runs:
                        r.font.size = Pt(9)

def add_callout(doc, text, title="NOTA"):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.right_indent = Inches(0.4)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    r_title = p.add_run(f"[{title}] ")
    r_title.bold = True
    r_title.font.color.rgb = RGBColor(31, 78, 121)
    r_text = p.add_run(text)
    r_text.italic = True
    r_text.font.size = Pt(9.5)

def main():
    template_path = "docs/Formato_propuesto_sumativa 01_2026.docx"
    output_path = "docs/Sumativa_01_Alexis_Ferrada_Alerta_Sede.docx"
    
    doc = docx.Document(template_path)
    
    # 1. Update Title in cover
    for p in doc.paragraphs:
        if p.style.name == "Subtitle" or "Proyecto" in p.text:
            p.text = "Alerta Sede · Sistema de Alerta Temprana y Gestión de Riesgo Climático\nINACAP Sede Maipú"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.bold = True
                r.font.size = Pt(16)
                r.font.color.rgb = RGBColor(31, 78, 121)
            break

    # 2. Update cover text in XML drawing
    for p in doc.paragraphs:
        xml_str = p._p.xml
        if "Nombre del docente" in xml_str:
            new_xml = xml_str.replace("Nombre y apellidos", "Manuel Esteban Rojas Villarroel")
            new_xml = new_xml.replace("Nombre de los integrantes del grupo:", "Nombre de los integrantes del grupo: Alexis Ferrada Pérez")
            new_xml = new_xml.replace("Fecha de entrega :", "Fecha de entrega: 5 de noviembre de 2026")
            new_xml = new_xml.replace("Fecha de entrega", "Fecha de entrega: 5 de noviembre de 2026")
            new_xml = new_xml.replace("Asignatura:", "Asignatura: Proyecto Integrado (TIHV43)")
            new_xml = new_xml.replace("Sección:", "Sección: TIHV43")
            new_elem = parse_xml(new_xml)
            p._p.getparent().replace(p._p, new_elem)
            break

    # We will remove placeholder body paragraphs and rebuild the content cleanly
    # Let's find index where RESUMEN EJECUTIVO starts (around P8)
    resumen_idx = None
    for idx, p in enumerate(doc.paragraphs):
        if "RESUMEN EJECUTIVO" in p.text:
            resumen_idx = idx
            break

    # Delete existing body paragraphs after table of contents
    if resumen_idx is not None:
        p_to_remove = doc.paragraphs[resumen_idx:]
        for p in p_to_remove:
            p._element.getparent().remove(p._element)

    # Also remove any initial empty tables if needed
    for t in list(doc.tables):
        t._element.getparent().remove(t._element)

    # --------------------------------------------------------------------------
    # Now append the official content structured exactly as in the template
    # --------------------------------------------------------------------------
    
    # RESUMEN EJECUTIVO
    h = doc.add_heading("RESUMEN EJECUTIVO", level=1)
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(6)
    
    p = doc.add_paragraph(
        "El presente informe técnico constituye la entrega formal de la Evaluación Sumativa 01 de la asignatura "
        "Proyecto Integrado (TIHV43). En él se documenta el diagnóstico del problema informático, el levantamiento y "
        "especificación de requerimientos de software, la determinación metodológica y el análisis ético y de seguridad "
        "para el proyecto \"Alerta Sede\", orientado a la comunidad educativa de INACAP Sede Maipú."
    )
    p.paragraph_format.space_after = Pt(6)

    p = doc.add_paragraph(
        "Históricamente, los frentes de mal tiempo intensos en la zona poniente de la Región Metropolitana —caracterizados "
        "por precipitaciones concentradas en pocas horas y fuertes ráfagas de viento— provocan el anegamiento de arterias críticas "
        "como Avenida Américo Vespucio y Segunda Transversal, colapsando el transporte público y los accesos a la sede. "
        "Ante la ausencia de un sistema tecnológico que anticipe estos escenarios, la toma de decisiones directivas "
        "ha dependido de evaluaciones reactivas y comunicaciones tardías, exponiendo a miles de estudiantes y docentes "
        "a traslados de alto riesgo físico e incertidumbre académica."
    )
    p.paragraph_format.space_after = Pt(6)

    p = doc.add_paragraph(
        "Para solucionar esta problemática, \"Alerta Sede\" implementa una arquitectura moderna de computación distribuida en el "
        "borde (Edge Computing sobre Cloudflare Workers y base de datos D1), integrando: (1) ingesta horaria automatizada desde "
        "la API de Open-Meteo para las coordenadas exactas de Sede Maipú; (2) un motor determinista de evaluación de riesgo contrastado "
        "con umbrales parametrizables; (3) un panel directivo que asiste al Administrador de Sede para aprobar la transición a clases online "
        "en dos clics; (4) una Progressive Web App (PWA) responsiva para la recepción inmediata de avisos y el envío colaborativo de reportes "
        "fotográficos de terreno con depuración automática a 30 días; y (5) un canal desacoplado mediante patrón Adaptador listo para integrarse "
        "con la App institucional de INACAP."
    )
    p.paragraph_format.space_after = Pt(14)

    # DESARROLLO
    h = doc.add_heading("DESARROLLO", level=1)
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(8)

    # 1. Identificación de antecedentes
    h2 = doc.add_heading("1. Identificación de antecedentes", level=2)
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(4)

    # a. Objetivo del Proyecto
    h3 = doc.add_heading("a. Objetivo del Proyecto", level=3)
    p_desc = doc.add_paragraph("Descripción del propósito del proyecto, problema que resuelve y valor que aporta a INACAP Sede Maipú:")
    p_desc.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    r = p.add_run("Objetivo General: ")
    r.bold = True
    p.add_run(
        "Desarrollar e implementar un sistema de software integral para la detección temprana de riesgos climáticos y la "
        "difusión oportuna de alertas institucionales en INACAP Sede Maipú, que permita a las autoridades de sede tomar "
        "decisiones operativas fundadas y notificar eficazmente a la comunidad antes de que se produzcan situaciones de peligro en los desplazamientos."
    )
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    r = p.add_run("Objetivos Específicos:\n")
    r.bold = True
    p.add_run(
        "1. Automatizar la ingesta de pronósticos meteorológicos hiperlocales (precipitación acumulada en 24h, precipitación horaria y ráfagas de viento) "
        "consultando cada 60 minutos la API pública de Open-Meteo en las coordenadas de la sede (-33.5118, -70.7523).\n"
        "2. Implementar un motor algorítmico de evaluación de riesgo que clasifique el estado en Verde, Amarillo o Rojo según umbrales de seguridad calibrados para Maipú.\n"
        "3. Diseñar un flujo de decisión ágil para el Administrador de Sede, permitiéndole revisar la recomendación automática y autorizar la emisión de avisos (clases online o aviso preventivo) en dos clics.\n"
        "4. Proveer una Progressive Web App (PWA) accesible y de bajo consumo de datos móviles para que docentes y estudiantes reciban alertas en tiempo real y puedan reportar anegamientos en terreno con evidencia fotográfica.\n"
        "5. Garantizar la trazabilidad y la seguridad técnica del sistema mediante registro inmutable de auditoría (tabla historial), sesiones seguras y purga periódica de datos personales a los 30 días."
    )
    p.paragraph_format.space_after = Pt(8)

    # b. Alcance
    h3 = doc.add_heading("b. Alcance", level=3)
    
    p = doc.add_paragraph()
    r = p.add_run("Elementos Incluidos (En Alcance):\n")
    r.bold = True
    p.add_run(
        "• Servicio desatendido en el Edge (Cloudflare Cron Trigger) para ingesta horaria de Open-Meteo.\n"
        "• Motor determinista de cálculo de nivel de riesgo y generador de recomendaciones directivas.\n"
        "• Módulo de configuración de umbrales meteorológicos con permisos exclusivos para el Administrador TI.\n"
        "• Consola web protegida para el Administrador de Sede con flujo de aprobación en dos clics y descarte justificado.\n"
        "• Progressive Web App (PWA) multiplataforma (Android, iOS, Desktop) para consulta de alertas y estado de la sede.\n"
        "• Módulo de reporte ciudadano de incidencias con captura fotográfica, compresión local y expiración programada.\n"
        "• Simulador interactivo de emergencias climáticas (escenarios de tormenta extrema y temporal) para pruebas y auditoría.\n"
        "• Interfaz de desacoplamiento con patrón de diseño Adaptador, lista para conectarse a la API oficial de la App INACAP."
    )
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    r = p.add_run("Elementos Excluidos (Fuera del Alcance):\n")
    r.bold = True
    p.add_run(
        "• Envío masivo de mensajería SMS comercial o llamadas telefónicas automatizadas.\n"
        "• Registro de asistencia en aula o gestión curricular docente (el sistema solo informa la modalidad de la clase).\n"
        "• Obras o modificaciones físicas en la infraestructura de drenaje de la comuna de Maipú.\n"
        "• Modificación directa en los servidores centrales de INACAP (la integración final se canalizará vía API REST institucional una vez concedidas las credenciales)."
    )
    p.paragraph_format.space_after = Pt(8)

    # c. Stakeholders
    h3 = doc.add_heading("c. Stakeholders", level=3)
    
    t_stk = doc.add_table(rows=1, cols=3)
    hdr_stk = t_stk.rows[0].cells
    hdr_stk[0].text = "Categoría / Rol"
    hdr_stk[1].text = "Actor / Entidad"
    hdr_stk[2].text = "Interés e Impacto en el Proyecto"
    
    stk_data = [
        ("Cliente / Sponsor Directo", "Vicerrectoría y Administración de Sede Maipú", "Máxima autoridad decisional. Autoriza suspensiones o paso a clases online. Alto interés en proteger a la comunidad y salvaguardar la continuidad operativa."),
        ("Administración Técnica TI", "Dirección de Tecnologías / Soporte TI Sede", "Configuración y calibración de umbrales meteorológicos, monitoreo de disponibilidad del servicio e integración de APIs."),
        ("Product Owner (Scrum)", "Alexis Ferrada Pérez", "Definición, priorización del Product Backlog y aseguramiento del valor funcional entregado a la sede."),
        ("Scrum Master & Dev Team", "Alexis Ferrada Pérez", "Planificación de sprints, arquitectura técnica, desarrollo de software, testing y despliegue continuo."),
        ("Usuarios Finales: Estudiantes", "Comunidad estudiantil INACAP Maipú", "Recepción oportuna de avisos preventivos en sus dispositivos; envío de reportes visuales de anegamiento en trayectos."),
        ("Usuarios Finales: Docentes", "Cuerpo docente de la sede", "Recepción de avisos para ajustar su planificación didáctica a entornos virtuales oportunamente.")
    ]
    for cat, act, imp in stk_data:
        row = t_stk.add_row().cells
        row[0].text = cat
        row[1].text = act
        row[2].text = imp
    style_table(t_stk, [Inches(1.8), Inches(2.0), Inches(2.7)])
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    # d. Supuestos y Restricciones
    h3 = doc.add_heading("d. Supuestos y Restricciones", level=3)
    p = doc.add_paragraph()
    r = p.add_run("Supuestos del Proyecto:\n")
    r.bold = True
    p.add_run(
        "• Disponibilidad sostenida de la API meteorológica de Open-Meteo con un uptime superior al 99.5%.\n"
        "• Acceso a conectividad de datos móviles (3G/4G/5G o Wi-Fi institucional) por parte de la comunidad de sede.\n"
        "• Disponibilidad del Administrador de Sede o directivo subrogante en horarios matutinos tempranos (06:30 a 07:30 hrs) para visar recomendaciones preventivas.\n"
        "• Vigencia del nivel gratuito de Cloudflare Workers y D1 para absorber la carga del piloto sin incurrir en costos monetarios."
    )
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    r = p.add_run("Restricciones del Proyecto:\n")
    r.bold = True
    p.add_run(
        "• Presupuesto Cero: Todo el despliegue debe sustentarse en capa gratuita Cloud (Cloudflare Free Tier).\n"
        "• Plazo Académico Estricto: El ciclo completo de desarrollo y evaluación sumativa debe completarse según el calendario fijado en el AAI.\n"
        "• Privacidad y Protección de Datos: Las fotografías de reportes comunitarios no deben almacenarse permanentemente ni contener datos sensibles; purga obligatoria a 30 días.\n"
        "• Principio de Autoridad: Los estudiantes y docentes no pueden emitir alertas públicas; solo el Administrador de Sede puede aprobar avisos masivos."
    )
    p.paragraph_format.space_after = Pt(8)

    # e. Hitos Principales
    h3 = doc.add_heading("e. Hitos Principales", level=3)
    t_hit = doc.add_table(rows=1, cols=4)
    hdr_hit = t_hit.rows[0].cells
    hdr_hit[0].text = "Hito"
    hdr_hit[1].text = "Descripción del Entregable"
    hdr_hit[2].text = "Fecha Estimada"
    hdr_hit[3].text = "Estado"

    hit_data = [
        ("H1: Diagnóstico y Requerimientos", "Entrega formal de Evaluación Sumativa 01 (Diagnóstico, RF, RNF, Metodología y Seguridad).", "05/11/2026", "Completado"),
        ("H2: Sprint 1 (Motor & Ingesta)", "Esquema D1, Worker en Edge, Cron Trigger horario y algoritmo de cálculo de riesgo.", "14/11/2026", "Completado (Prototipo)"),
        ("H3: Sprint 2 (PWA & Aprobación)", "Consola directiva de 2 clics, bandeja de avisos institucional y PWA responsive.", "28/11/2026", "Completado (Prototipo)"),
        ("H4: Sprint 3 (Reportes & Adaptador)", "Módulo de fotos con compresión, purga a 30 días y patrón Adaptador para App INACAP.", "09/12/2026", "Completado (Prototipo)"),
        ("H5: Cierre y Defensa Final", "Auditoría de rendimiento, documentación de arquitectura final y defensa ante comisión.", "Diciembre 2026", "Planificado")
    ]
    for h_code, desc, f_est, est in hit_data:
        row = t_hit.add_row().cells
        row[0].text = h_code
        row[1].text = desc
        row[2].text = f_est
        row[3].text = est
    style_table(t_hit, [Inches(1.8), Inches(2.6), Inches(1.1), Inches(1.0)])
    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # 2. Planificación del levantamiento de datos
    h2 = doc.add_heading("2. Planificación del levantamiento de datos e información de interés", level=2)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(4)

    h3 = doc.add_heading("a. Cronograma General", level=3)
    p = doc.add_paragraph(
        "El cronograma de trabajo adopta un enfoque iterativo incremental basado en Sprints de dos semanas de duración, "
        "garantizando entregables de software ejecutables y auditables al final de cada iteración. La duración total del proyecto "
        "comprende 9 semanas, sincronizadas con las etapas formativas de la asignatura Proyecto Integrado:"
    )
    p.paragraph_format.space_after = Pt(6)

    t_cron = doc.add_table(rows=1, cols=5)
    hdr_c = t_cron.rows[0].cells
    hdr_c[0].text = "Tarea / Fase"
    hdr_c[1].text = "Inicio"
    hdr_c[2].text = "Fin"
    hdr_c[3].text = "Duración"
    hdr_c[4].text = "Dependencias"

    cron_data = [
        ("Definición y Diagnóstico del Proyecto", "22/10/2026", "05/11/2026", "14 días", "Ninguna"),
        ("Levantamiento Técnico de Datos y APIs", "25/10/2026", "31/10/2026", "7 días", "Definición"),
        ("Sprint 1: Base de Datos D1 y Motor de Riesgo", "01/11/2026", "14/11/2026", "14 días", "Levantamiento"),
        ("Sprint 2: Front-End PWA y Consola Directiva", "15/11/2026", "28/11/2026", "14 días", "Sprint 1"),
        ("Sprint 3: Reportes de Terreno y Adaptador App", "29/11/2026", "09/12/2026", "11 días", "Sprint 2"),
        ("Pruebas de Integración y Simulacro de Tormenta", "10/12/2026", "15/12/2026", "6 días", "Sprint 3"),
        ("Entrega Final y Memoria del Proyecto", "16/12/2026", "22/12/2026", "7 días", "Pruebas"),
        ("Cierre y Defensa del Proyecto", "23/12/2026", "28/12/2026", "5 días", "Entrega Final")
    ]
    for f, ini, fin, dur, dep in cron_data:
        row = t_cron.add_row().cells
        row[0].text = f
        row[1].text = ini
        row[2].text = fin
        row[3].text = dur
        row[4].text = dep
    style_table(t_cron, [Inches(2.4), Inches(1.0), Inches(1.0), Inches(0.9), Inches(1.2)])
    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # 3. Especificación de las necesidades
    h2 = doc.add_heading("3. Especificación de las necesidades", level=2)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(4)

    h3 = doc.add_heading("a. Descripción General", level=3)
    p = doc.add_paragraph(
        "Alerta Sede es una solución de software orientada a la gobernanza y mitigación del riesgo climático en INACAP Sede Maipú. "
        "Su arquitectura opera en la red de borde de Cloudflare, integrando un Worker en TypeScript, almacenamiento relacional en Cloudflare D1 "
        "y una Progressive Web App (PWA) de alto rendimiento. Cada 60 minutos, una tarea programada consulta los pronósticos hiperlocales de Open-Meteo. "
        "El motor algorítmico evalúa la lluvia en 24 horas, lluvia horaria y viento, comparándolos contra umbrales parametrizados. "
        "Si se supera el umbral de alerta (Amarillo o Rojo), se genera una recomendación directiva predefinida. "
        "El Administrador de Sede puede aprobar la emisión del aviso con dos clics, distribuyendo la notificación instantáneamente a la PWA de estudiantes "
        "y docentes, y a futuro a través de la App oficial de INACAP gracias al desacoplamiento provisto por el patrón Adaptador."
    )
    p.paragraph_format.space_after = Pt(6)

    # b. Historias de Usuario
    h3 = doc.add_heading("b. Historias de Usuario", level=3)
    p = doc.add_paragraph("A continuación se especifican las Historias de Usuario de acuerdo con la plantilla oficial y los criterios de evaluación:")
    p.paragraph_format.space_after = Pt(4)

    t_hdu = doc.add_table(rows=1, cols=4)
    hdr_h = t_hdu.rows[0].cells
    hdr_h[0].text = "ID / Título"
    hdr_h[1].text = "Rol / Descripción"
    hdr_h[2].text = "Propósito / Valor"
    hdr_h[3].text = "Criterios de Aceptación Clave"

    hdu_data = [
        ("HDU-01: Monitoreo Horario Automático", "Como Administrador de Sede, quiero que el sistema consulte Open-Meteo cada hora", "Anticiparme a eventos climáticos severos sin depender de revisión manual de pronósticos.", "• Ejecución puntual cada 60 min vía Cron.\n• Clasificación Verde/Amarillo/Rojo según umbrales.\n• Generación automática de recomendación pendiente si hay riesgo."),
        ("HDU-02: Aprobación en Dos Clics", "Como Administrador de Sede, quiero validar y emitir avisos en solo dos acciones", "Notificar a la comunidad con extrema rapidez antes de las 07:00 AM.", "• Despliegue de motivo y mensaje sugerido.\n• Botón directo de aprobación con cambio de estado inmediato.\n• Registro de motivo obligatorio en caso de descarte."),
        ("HDU-03: Visualización de Alertas", "Como Estudiante, quiero ver el semáforo de riesgo y los comunicados en mi celular", "Tomar decisiones seguras de traslado y saber si mis clases pasan a modalidad online.", "• Indicador visual de color y tipografía clara.\n• Actualización automática en segundo plano cada 20s.\n• Texto explícito de la acción a seguir."),
        ("HDU-04: Reporte con Foto en Terreno", "Como Docente o Estudiante, quiero enviar una fotografía de anegamientos cercanos", "Informar a las autoridades de emergencias locales no detectadas por satélite.", "• Captura directa desde la cámara móvil.\n• Compresión local obligatoria (<150 KB).\n• Eliminación programada a 30 días por privacidad."),
        ("HDU-05: Ajuste de Umbrales Críticos", "Como Administrador TI, quiero modificar los valores de alerta amarilla y roja", "Adaptar la sensibilidad a la capacidad de absorción y drenaje real de la sede.", "• Acceso restringido al rol admin_ti.\n• Validación: umbral amarillo < umbral rojo.\n• Registro histórico de auditoría con fecha y autor.")
    ]
    for id_h, rol, val, crit in hdu_data:
        row = t_hdu.add_row().cells
        row[0].text = id_h
        row[1].text = rol
        row[2].text = val
        row[3].text = crit
    style_table(t_hdu, [Inches(1.6), Inches(1.8), Inches(1.6), Inches(1.6)])
    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # c. Requerimientos Funcionales
    h3 = doc.add_heading("c. Requerimientos Funcionales", level=3)
    
    t_rf = doc.add_table(rows=1, cols=4)
    hdr_rf = t_rf.rows[0].cells
    hdr_rf[0].text = "Código"
    hdr_rf[1].text = "Nombre"
    hdr_rf[2].text = "Descripción Técnica del Requerimiento"
    hdr_rf[3].text = "Prioridad"

    rf_data = [
        ("RF01", "Ingesta Meteorológica Programada", "El sistema debe conectarse cada hora a Open-Meteo para extraer lluvia horaria, acumulada 24h y ráfagas de viento en Sede Maipú.", "Must Have"),
        ("RF02", "Motor de Evaluación de Riesgo", "El sistema debe contrastar el pronóstico contra la tabla de umbrales y determinar el nivel Verde, Amarillo o Rojo.", "Must Have"),
        ("RF03", "Generación de Recomendación", "Al detectar nivel Amarillo o Rojo, el sistema debe redactar automáticamente una recomendación con mensaje institucional.", "Must Have"),
        ("RF04", "Aprobación Directiva en Dos Clics", "El Administrador de Sede debe poder aprobar la recomendación desde la consola directiva, emitiendo el aviso de inmediato.", "Must Have"),
        ("RF05", "Descarte Justificado de Alertas", "El Administrador de Sede debe poder descartar una recomendación registrando un motivo en texto obligatorio para auditoría.", "Should Have"),
        ("RF06", "Bandeja de Avisos PWA", "La aplicación debe presentar a la comunidad los avisos activos con fecha, nivel de riesgo y mensaje institucional.", "Must Have"),
        ("RF07", "Reportes Ciudadanos con Fotografía", "Los usuarios autenticados deben poder capturar y enviar reportes de anegamiento con fotografía comprimida.", "Should Have"),
        ("RF08", "Control de Acceso Basado en Roles", "El sistema debe controlar los permisos y vistas según rol asignado (admin_sede, admin_ti, comunidad).", "Must Have"),
        ("RF09", "Simulador de Escenarios Climáticos", "El sistema debe proveer escenarios sintéticos (tormenta severa, temporal) para pruebas controladas de los flujos de alerta.", "Could Have"),
        ("RF10", "Bitácora Inmutable de Auditoría", "Toda modificación de umbral, aprobación de aviso o descarte debe persistirse en la tabla historial con marca temporal.", "Must Have")
    ]
    for c_rf, n_rf, d_rf, p_rf in rf_data:
        row = t_rf.add_row().cells
        row[0].text = c_rf
        row[1].text = n_rf
        row[2].text = d_rf
        row[3].text = p_rf
    style_table(t_rf, [Inches(0.9), Inches(1.8), Inches(3.0), Inches(0.9)])
    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # d. Requerimientos No Funcionales
    h3 = doc.add_heading("d. Requerimientos No Funcionales", level=3)
    
    t_rnf = doc.add_table(rows=1, cols=3)
    hdr_rnf = t_rnf.rows[0].cells
    hdr_rnf[0].text = "Código / Atributo"
    hdr_rnf[1].text = "Definición del Atributo"
    hdr_rnf[2].text = "Métrica Cuantitativa y Método de Verificación"

    rnf_data = [
        ("RNF01: Latencia y Rendimiento", "Tiempo de respuesta de consultas en el Edge.", "El 95% de las solicitudes a la API de estado deben responder en menos de 250 ms bajo condiciones normales de red."),
        ("RNF02: Disponibilidad", "Continuidad operativa del servicio ante emergencias.", "Disponibilidad del 99.9% anual respaldada por la infraestructura Serverless distribuida globalmente de Cloudflare."),
        ("RNF03: Seguridad en Tránsito", "Protección criptográfica de todas las comunicaciones.", "Uso estricto de HTTPS (TLS 1.3); autenticación mediante tokens criptográficos opacos generados con crypto.randomUUID()."),
        ("RNF04: Eficiencia de Datos", "Optimización del uso de red móvil para estudiantes.", "Las fotografías adjuntas a reportes ciudadanos se comprimen en el cliente a un peso inferior a 150 KB antes de la transmisión."),
        ("RNF05: Usabilidad y Accesibilidad", "Compatibilidad en dispositivos móviles diversos.", "Diseño responsivo adaptable desde pantallas de 320px; cumplimiento de estándares de contraste WCAG 2.1 AA e instalable como PWA."),
        ("RNF06: Desacoplamiento de Canales", "Facilidad de integración futura con sistemas INACAP.", "Implementación del patrón Adaptador (Adapter Pattern); el paso del simulador a la App INACAP se efectúa cambiando una variable de entorno.")
    ]
    for c_rnf, d_rnf, m_rnf in rnf_data:
        row = t_rnf.add_row().cells
        row[0].text = c_rnf
        row[1].text = d_rnf
        row[2].text = m_rnf
    style_table(t_rnf, [Inches(1.8), Inches(2.2), Inches(2.6)])
    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # e. Criterios de Aceptación
    h3 = doc.add_heading("e. Criterios de Aceptación", level=3)
    p = doc.add_paragraph("A continuación se detallan los Criterios de Aceptación formales utilizando la estructura Given-When-Then (Dado / Cuando / Entonces):")
    p.paragraph_format.space_after = Pt(4)

    crit_list = [
        ("Criterio RF02 / RF03 (Detección y Recomendación):", 
         "• Dado que la tarea programada consulta a Open-Meteo y detecta una lluvia proyectada de 30 mm en 24h (umbral rojo > 25 mm).\n"
         "• Cuando el motor de riesgo procesa la evaluación horaria.\n"
         "• Entonces el sistema debe asignar el nivel 'rojo', asociar la acción 'clases_online', redactar el mensaje institucional y persistir la recomendación en estado 'pendiente'."),
        ("Criterio RF04 (Aprobación Directiva):", 
         "• Dado que existe una recomendación en estado 'pendiente' visible en la consola del Administrador de Sede.\n"
         "• Cuando la autoridad presiona el botón 'Aprobar y Emitir Aviso'.\n"
         "• Entonces el estado se actualiza a 'aprobada', se registra el ID del directivo, se publica en la tabla 'avisos' y se retorna respuesta HTTP 200 en menos de 500 ms."),
        ("Criterio RF05 (Descarte de Recomendación):", 
         "• Dado que el Administrador de Sede evalúa en terreno que la infraestructura no corre peligro a pesar de la alerta.\n"
         "• Cuando selecciona 'Descartar' e ingresa un motivo explicativo.\n"
         "• Entonces el sistema valida que el motivo tenga texto válido, cambia el estado a 'descartada' y persiste la justificación en la tabla 'recomendaciones'."),
        ("Criterio RF07 (Reporte con Foto y Purga a 30 Días):", 
         "• Dado que un estudiante autenticado captura una imagen de inundación en su dispositivo móvil.\n"
         "• Cuando confirma el envío con una descripción del lugar.\n"
         "• Entonces el cliente comprime la imagen a menos de 150 KB, el servidor la almacena en D1 asociada al usuario y programa su expiración automática tras 30 días.")
    ]
    for c_tit, c_body in crit_list:
        p = doc.add_paragraph()
        r = p.add_run(f"{c_tit}\n")
        r.bold = True
        p.add_run(c_body)
        p.paragraph_format.space_after = Pt(4)

    # 4. Determinación de las metodologías y necesidades de seguridad
    h2 = doc.add_heading("4. Determinación de las metodologías y necesidades de seguridad.", level=2)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(4)

    h3 = doc.add_heading("a. Compara metodologías", level=3)
    p = doc.add_paragraph(
        "Se evalúan tres enfoques metodológicos de ingeniería de software para determinar el modelo más idóneo frente a la problemática de Alerta Sede:"
    )
    p.paragraph_format.space_after = Pt(6)

    t_met = doc.add_table(rows=1, cols=4)
    hdr_m = t_met.rows[0].cells
    hdr_m[0].text = "Criterio de Evaluación"
    hdr_m[1].text = "Metodología Cascada (Waterfall)"
    hdr_m[2].text = "Metodología Kanban"
    hdr_m[3].text = "Metodología Scrum (Seleccionada)"

    met_data = [
        ("Flexibilidad ante Cambios", "Muy baja. Los requisitos se congelan al inicio; cualquier cambio altera drásticamente costos y plazos.", "Alta. Los requerimientos se gestionan en flujo continuo sin compromisos de alcance fijo.", "Muy Alta. Permite ajustar el Product Backlog al inicio de cada Sprint quincenal."),
        ("Frecuencia de Entregables", "Única entrega final tardía al concluir todo el ciclo de desarrollo.", "Despliegue continuo de tareas individuales a medida que superan el límite WIP.", "Entregas periódicas de software ejecutable y testeable cada 2 semanas."),
        ("Gestión de la Incertidumbre", "Deficiente para prototipos que requieren validación de APIs externas y usuarios.", "Moderada, orientada principalmente a soporte y mantenimiento continuo.", "Excelente para proyectos de innovación, simulaciones climáticas y pilotos."),
        ("Participación del Cliente", "Esporádica, concentrada en el inicio (contrato) y al final (recepción).", "Continua pero asincrónica mediante priorización del backlog visual.", "Estructurada y activa en ceremonias de Sprint Planning, Review y Demos."),
        ("Mitigación de Riesgos", "Tardía. Los errores de diseño o integración se evidencian en las pruebas finales.", "Buena en control de cuellos de botella, pero sin visión de hitos estrictos.", "Temprana. Las hipótesis técnicas se prueban en código ejecutable desde el Sprint 1.")
    ]
    for c_m, casc, kan, sc in met_data:
        row = t_met.add_row().cells
        row[0].text = c_m
        row[1].text = casc
        row[2].text = kan
        row[3].text = sc
    style_table(t_met, [Inches(1.6), Inches(1.6), Inches(1.6), Inches(1.8)])
    doc.add_paragraph().paragraph_format.space_after = Pt(8)

    # b. Selección y Justificación de la Metodología
    h3 = doc.add_heading("b. Selección y Justificación de la Metodología", level=3)
    p = doc.add_paragraph(
        "Se selecciona Scrum adaptado a ciclos de dos semanas como marco de trabajo para Alerta Sede. Esta elección se fundamenta en:"
    )
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph(
        "1. Ciclos Cortos de Experimentación y Ajuste: El comportamiento de las variables meteorológicas y la calibración de umbrales "
        "requieren retroalimentación continua con datos reales y simulados. Scrum permite desplegar un MVP temprano en el Sprint 1 e iterar "
        "la precisión de las recomendaciones en los Sprints subsiguientes.\n"
        "2. Articulación con el Calendario Académico: Los Sprints quincenales se sincronizan de forma natural con los hitos de evaluación "
        "del ramo Proyecto Integrado (Sumativa 1: Diagnóstico; Sumativa 2: Arquitectura y Modelado; Sumativa 3: Implementación y Pruebas).\n"
        "3. Enfoque Basado en Valor para el Usuario: Cada incremento de software produce una funcionalidad operable (desde el motor de riesgo "
        "hasta la PWA responsiva), garantizando que el tiempo de desarrollo se enfoque estrictamente en las prioridades de seguridad de la sede."
    )
    p.paragraph_format.space_after = Pt(8)

    # c. Seguridad
    h3 = doc.add_heading("c. Seguridad", level=3)
    p = doc.add_paragraph(
        "En estricto cumplimiento del Criterio de Evaluación 1.1.5 de la Guía ABPro, el proyecto aborda la seguridad informática "
        "desde dos perspectivas indisolubles: la rigurosidad técnica y el razonamiento ético-profesional."
    )
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    r = p.add_run("1. Seguridad Técnica Informática:\n")
    r.bold = True
    p.add_run(
        "• Segregación Estricta de Funciones (RBAC): Los permisos están rigurosamente compartimentados. Solo el Administrador de Sede puede aprobar avisos masivos, y solo el Administrador TI puede calibrar umbrales. Esto evita la emisión accidental o maliciosa de falsas alarmas que paralicen la actividad académica.\n"
        "• Autenticación e Integridad de Sesiones: Empleo de tokens criptográficos aleatorios generados en el Edge (crypto.randomUUID()) con tiempo de caducidad controlado, mitigando riesgos de suplantación de identidad.\n"
        "• Protección de Datos y Privacidad por Diseño (Privacy by Design): Las evidencias fotográficas enviadas por estudiantes y docentes se depuran automáticamente a los 30 días mediante tareas de limpieza programada, evitando la acumulación innecesaria de información visual y protegiendo la privacidad ciudadana.\n"
        "• Resiliencia y Mitigación DDoS: Al estar desplegado sobre la infraestructura global de Cloudflare, el sistema cuenta con protección automática contra ataques volumétricos de denegación de servicio."
    )
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph()
    r = p.add_run("2. Razonamiento Ético Profesional y Responsabilidad Social:\n")
    r.bold = True
    p.add_run(
        "• Deber de Cuidado y Protección de la Vida: Como futuros ingenieros informáticos, el desarrollo de software no puede desligarse del bienestar de las personas. Diseñar un sistema que prevenga traslados en medio de temporales severos constituye una contribución tangible a la seguridad física y psicológica de los estudiantes.\n"
        "• Prevención de Pánico y Veracidad Informativa: Automatizar el cálculo del riesgo no significa deshumanizar la decisión. El sistema incorpora intencionalmente un filtro humano obligatorio (la validación del Administrador de Sede) para evitar que anomalías estadísticas en las APIs meteorológicas desaten alarmas innecesarias.\n"
        "• Accesibilidad e Inclusión Digital: La elección de una PWA ligera y de bajo consumo de red asegura que ningún estudiante quede desinformado por limitaciones en su plan de datos móviles o por utilizar dispositivos de gamas inferiores."
    )
    p.paragraph_format.space_after = Pt(12)

    # CONCLUSIONES
    h = doc.add_heading("CONCLUSIONES", level=1)
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(6)

    p = doc.add_paragraph(
        "1. El diagnóstico realizado constata que la falta de automatización y de canales de notificación temprana en INACAP Sede Maipú "
        "genera incertidumbre y riesgos evitables en los desplazamientos de la comunidad durante emergencias climáticas. \"Alerta Sede\" "
        "resuelve esta brecha mediante un monitoreo preventivo continuo que asiste la toma de decisiones directivas.\n"
        "2. La especificación formal de 10 Requerimientos Funcionales y 6 Requerimientos No Funcionales proporciona una base técnica "
        "rigurosa, medible y orientada a los atributos de calidad esenciales: alta disponibilidad (99.9%), baja latencia (<250 ms) y seguridad integral.\n"
        "3. La arquitectura Serverless en el borde (Cloudflare Workers + D1) demuestra que es factible construir soluciones de nivel "
        "corporativo sin costos de infraestructura, cumpliendo plenamente con la restricción de presupuesto cero para el estudiante.\n"
        "4. La metodología Scrum adaptada a ciclos quincenales asegura la mitigación temprana de riesgos técnicos y una entrega incremental "
        "de software verificable, totalmente alineada con las rúbricas y fases formativas del ramo Proyecto Integrado.\n"
        "5. El compromiso ético y la seguridad técnica integrados en la solución demuestran que la ingeniería informática debe ejercerse "
        "con responsabilidad social, priorizando en todo momento la protección y el bienestar de la comunidad educativa."
    )
    p.paragraph_format.space_after = Pt(14)

    # REFERENCIAS BIBLIOGRÁFICAS
    h = doc.add_heading("REFERENCIAS BIBLIOGRÁFICAS", level=1)
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(6)

    refs = [
        "Beck, K., Beedle, M., van Bennekum, A., Cockburn, A., Cunningham, W., Fowler, M., ... & Thomas, D. (2001). Manifesto for Agile Software Development. Agile Alliance.",
        "Cloudflare. (2026). Cloudflare Workers and D1 Database Documentation. Cloudflare Docs. Recuperado de https://developers.cloudflare.com/",
        "IEEE Computer Society. (2014). Guide to the Software Engineering Body of Knowledge (SWEBOK Guide V3.0). IEEE.",
        "INACAP. (2026). Guía de Trabajo 1: Diagnóstico del Problema Informático (ABPro Unidad 1). Área Académica Tecnologías de Información y Ciberseguridad. Código Asignatura: TIHV43.",
        "Open-Meteo. (2026). Free Weather Forecast API Documentation. Open-Meteo GmbH. Recuperado de https://open-meteo.com/",
        "Pressman, R. S., & Maxim, B. R. (2020). Software Engineering: A Practitioner's Approach (9th ed.). McGraw-Hill Education.",
        "Sommerville, I. (2016). Software Engineering (10th ed.). Pearson."
    ]
    for r_text in refs:
        p = doc.add_paragraph(r_text)
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        p.paragraph_format.space_after = Pt(4)

    # ANEXOS
    h = doc.add_heading("ANEXOS", level=1)
    h.paragraph_format.space_before = Pt(14)
    h.paragraph_format.space_after = Pt(6)

    p = doc.add_paragraph()
    r = p.add_run("Anexo 1: Repositorio y Arquitectura del Código Fuente\n")
    r.bold = True
    p.add_run(
        "El código fuente completo del prototipo funcional, base de datos relacional y pruebas unitarias/locales se encuentra en el proyecto alerta-sede:\n"
        "• src/index.ts: API REST y despachador de tareas horarias programadas (Cron Triggers).\n"
        "• src/riesgo.ts: Motor de inferencia de riesgos climáticos y cálculo de ventanas móviles de 24 horas.\n"
        "• src/canal.ts: Implementación del patrón Adaptador para segregación entre el simulador y la App institucional INACAP.\n"
        "• schema.sql: Esquema relacional de 8 tablas con integridad referencial en SQLite/D1.\n"
        "• public/: Progressive Web App (HTML5, CSS modular, JS nativo, Service Worker e íconos)."
    )
    p.paragraph_format.space_after = Pt(6)

    p = doc.add_paragraph()
    r = p.add_run("Anexo 2: Resumen del Modelo de Datos Relacional (Cloudflare D1)\n")
    r.bold = True
    p.add_run(
        "• usuarios: Credenciales de acceso, nombre, rol (admin_sede, admin_ti, comunidad).\n"
        "• sesiones: Tokens criptográficos con tiempo de expiración.\n"
        "• umbrales: Parámetros métricos comunales (lluvia_24h, lluvia_hora, viento).\n"
        "• evaluaciones: Registro periódico de datos meteorológicos y nivel calculado.\n"
        "• recomendaciones: Propuestas institucionales de acción (clases_online, aviso_preventivo).\n"
        "• avisos: Comunicados oficiales validados por la autoridad y difundidos a la comunidad.\n"
        "• reportes: Incidencias de terreno con imagen comprimida y fecha de caducidad a 30 días.\n"
        "• historial: Bitácora inmutable de auditoría para trazabilidad de decisiones."
    )
    p.paragraph_format.space_after = Pt(6)

    doc.save(output_path)
    print(f"Successfully generated {output_path}")

if __name__ == "__main__":
    main()
