#!/usr/bin/env python3
"""
Helper para rellenar el informe U3 preservando el formato INACAP.
Inserta párrafos y viñetas justo después de un encabezado exacto.
Uso: python3 _fill_informe.py
"""
from docx import Document

DOC = "INFORME_FINAL_SUMATIVA_03_Alerta_Sede.docx"


def find_heading(doc, text):
    for p in doc.paragraphs:
        if p.text.strip() == text.strip():
            return p
    raise SystemExit(f"Encabezado no encontrado: {text}")


def insert_blocks_after(doc, heading, blocks):
    """blocks: lista de tuplas ('p', texto) o ('bullet', texto)."""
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


def main():
    d = Document(DOC)

    insert_blocks_after(
        d,
        "1.1. Estructura del Equipo y Roles Asignados",
        [
            ("p", "El proyecto Alerta Sede fue desarrollado bajo una estructura de equipo unipersonal (Grupo G08), en la que el estudiante Alexis Ferrada Pérez asumió la totalidad de los roles del ciclo de vida del software. La distribución de responsabilidades se organizó por fase metodológica del proyecto, garantizando trazabilidad y continuidad entre las unidades 1, 2 y 3."),
            ("bullet", "Analista de Sistemas y Levantamiento de Requerimientos (Unidad 1)."),
            ("bullet", "Arquitecto de Solución y Diseño 4+1 de Microservicios (Unidad 2)."),
            ("bullet", "Desarrollador Full-Stack — Frontend y Backend (Unidad 3)."),
            ("bullet", "Administrador de Base de Datos — Modelo relacional y no relacional (Unidad 3)."),
            ("bullet", "QA / Tester — Plan, ejecución y validación de pruebas (Unidad 3)."),
            ("bullet", "Documentador y Gestor de Proyecto — Informes y tablero Kanban (todas las unidades)."),
        ],
    )

    insert_blocks_after(
        d,
        "1.2. Perfiles, Calificaciones y Funciones Relevantes por Integrante",
        [
            ("p", "Alexis Ferrada Pérez — Estudiante del Área de Tecnologías de Información y Ciberseguridad, INACAP Sede Maipú. Durante el proyecto integró las funciones de análisis, diseño, desarrollo y aseguramiento de calidad, aplicando metodología ágil Kanban y control de versiones Git/GitHub para mantener la trazabilidad de cada entrega."),
            ("p", "Funciones relevantes por unidad:"),
            ("bullet", "Unidad 1 — Diagnóstico: técnica de los 5 porqués, levantamiento de requerimientos, objetivos SMART y matriz de trazabilidad."),
            ("bullet", "Unidad 2 — Diseño: arquitectura de microservicios desacoplados, modelo 4+1 de Kruchten, modelo de datos normalizado (3FN) y diseño UX/UI."),
            ("bullet", "Unidad 3 — Implementación: desarrollo frontend (React), backend (Node.js), base de datos (PostgreSQL), patrones de seguridad y plan de pruebas."),
        ],
    )

    d.save(DOC)
    print("Sección I rellenada correctamente.")


if __name__ == "__main__":
    main()
