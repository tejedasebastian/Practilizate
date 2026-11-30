"""Build the Word report and the PowerPoint deck from the project artifacts.

Usage:
    python scripts/build_reports.py
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches
from pptx.util import Pt as PptPt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ANALYTICS = PROJECT_ROOT / "artifacts" / "analytics"
DOCX_PATH = PROJECT_ROOT / "docs" / "informe-practilizate.docx"
PPTX_PATH = PROJECT_ROOT / "docs" / "practilizate-demo.pptx"
CHECK_PATH = ANALYTICS / "office_check.json"

NAVY = RGBColor(0x1F, 0x38, 0x64)
BLUE = RGBColor(0x2E, 0x75, 0xB6)
GREY = RGBColor(0x6B, 0x72, 0x80)
INK = RGBColor(0x1F, 0x29, 0x37)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

PPT_NAVY = PptRGB(0x1F, 0x38, 0x64)
PPT_BLUE = PptRGB(0x2E, 0x75, 0xB6)
PPT_TEAL = PptRGB(0x2A, 0x9D, 0x8F)
PPT_GREY = PptRGB(0x6B, 0x72, 0x80)
PPT_LIGHT = PptRGB(0xEA, 0xF2, 0xFB)
PPT_WHITE = PptRGB(0xFF, 0xFF, 0xFF)


def load_insights() -> dict:
    return json.loads((ANALYTICS / "insights.json").read_text(encoding="utf-8"))


def load_sql() -> dict:
    return json.loads((ANALYTICS / "sql_analytics.json").read_text(encoding="utf-8"))


def _money(value: float) -> str:
    return f"S/ {value:,.0f}"


def _pct(value: float) -> str:
    return f"{value:.1%}"


def _field(paragraph, instruction: str) -> None:
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def _shade(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shade = OxmlElement("w:shd")
    shade.set(qn("w:fill"), color)
    tc_pr.append(shade)


def _table(
    doc: Document, headers: list[str], rows: list[list[str]], widths: list[float] | None = None
):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.text = ""
        run = cell.paragraphs[0].add_run(header)
        run.bold = True
        run.font.color.rgb = WHITE
        run.font.size = Pt(9)
        _shade(cell, "1F3864")
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = ""
            run = cells[index].paragraphs[0].add_run(str(value))
            run.font.size = Pt(8.5)
            if index == 0:
                run.bold = True
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Cm(width)
    return table


def _caption(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.italic = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = GREY


def build_docx(insights: dict, sql: dict) -> None:
    snapshot = insights["snapshot"]
    salary = insights["salary"]
    quality = insights["quality"]
    companies = insights["companies"]
    weekly = insights["weekly"]
    deadlines = insights["deadlines"]

    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(1.8)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12
    for name, size in (("Heading 1", 18), ("Heading 2", 13), ("Heading 3", 11)):
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = NAVY
        style.font.bold = True
        style.paragraph_format.space_before = Pt(14)
        style.paragraph_format.space_after = Pt(6)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run("Practilizate · informe del snapshot · página ")
    footer_run.font.size = Pt(8)
    footer_run.font.color.rgb = GREY
    _field(footer, "PAGE")

    for _ in range(4):
        doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = title.add_run("Practilizate")
    run.font.size = Pt(40)
    run.font.bold = True
    run.font.color.rgb = NAVY
    subtitle = doc.add_paragraph()
    run = subtitle.add_run("Del aviso público al producto de datos")
    run.font.size = Pt(20)
    run.font.color.rgb = BLUE
    meta = doc.add_paragraph()
    run = meta.add_run(
        f"Observatorio de prácticas preprofesionales del Perú\n"
        f"Snapshot {snapshot['as_of'][:10]} · {snapshot['offers']} ofertas · "
        f"{snapshot['companies']} empresas\n"
        f"Documento generado el {date.today().isoformat()}"
    )
    run.font.size = Pt(11)
    run.font.color.rgb = GREY
    doc.add_page_break()

    doc.add_heading("Contenido", level=1)
    toc = doc.add_paragraph()
    _field(toc, 'TOC \\o "1-2" \\h \\z \\u')
    note = doc.add_paragraph()
    run = note.add_run(
        "Nota: si el índice aparece vacío, actualízalo con Ctrl+E / F9 o "
        "Referencias → Actualizar tabla."
    )
    run.italic = True
    run.font.size = Pt(8.5)
    run.font.color.rgb = GREY
    doc.add_page_break()

    doc.add_heading("1. Resumen ejecutivo", level=1)
    doc.add_paragraph(
        "Practilizate convierte avisos públicos de prácticas en un pipeline "
        "reproducible: ingesta con caché, normalización, 17 reglas de calidad, "
        "modelo estrella en PostgreSQL y salidas en CSV, Excel, HTML y Power BI. "
        "El snapshot analizado contiene las ofertas publicadas hasta el "
        f"{snapshot['as_of'][:10]}."
    )
    doc.add_paragraph(
        f"La subvención mediana es {_money(salary['median'])} y el {_pct(snapshot['salary_coverage'])} "
        f"de las ofertas declara monto. Excel aparece en {insights['skills']['excel_offers']} "
        f"avisos y Power BI en {insights['skills']['power_bi_offers']}. El {_pct(companies['top10_share'])} "
        f"de las ofertas se concentra en 10 empresas, con un Gini de {companies['gini']:.2f}. "
        f"La calidad media es {_pct(quality['mean'])} y no hay reglas críticas fallidas "
        "en el snapshot de referencia."
    )
    _table(
        doc,
        ["Indicador", "Valor"],
        [
            ["Ofertas", f"{snapshot['offers']:,}"],
            ["Empresas", f"{snapshot['companies']:,}"],
            ["Carreras", f"{snapshot['careers']:,}"],
            ["Habilidades", f"{snapshot['skills']:,}"],
            ["Cobertura de subvención", _pct(snapshot["salary_coverage"])],
            ["Calidad media", _pct(quality["mean"])],
            ["Ofertas por vencer", f"{deadlines['expiring_soon']:,}"],
        ],
        widths=[7.5, 6.0],
    )
    _caption(doc, "Tabla 1. Cobertura del snapshot live de referencia.")

    doc.add_heading("2. Contexto y método", level=1)
    doc.add_paragraph(
        "El proyecto nace de una pregunta concreta: ¿qué habilidades, empresas y "
        "rangos de subvención enfrenta un estudiante que busca prácticas en Lima? "
        "La respuesta se construye con datos públicos y un proceso auditable, no "
        "con una captura manual de avisos."
    )
    doc.add_heading("2.1 Pipeline", level=2)
    doc.add_paragraph(
        "ingest → normalize → quality → load → export. Cada etapa tiene un contrato "
        "Pydantic, logs estructurados y artefactos con checksum. La ingesta respeta "
        "robots.txt, usa caché y un límite de tasa. El E2E corre contra PostgreSQL "
        "y fixtures deterministas; nunca llama al sitio público."
    )
    doc.add_heading("2.2 Modelo de datos", level=2)
    doc.add_paragraph(
        "El modelo estrella tiene dimensiones de fecha, empresa, ubicación, carrera, "
        "habilidad, modalidad y asistencia; una tabla de hechos de ofertas; y puentes "
        "para carreras y habilidades. Una vista de dashboard alimenta las salidas "
        "analíticas y el reporte Power BI."
    )
    doc.add_heading("2.3 Calidad", level=2)
    doc.add_paragraph(
        "Las 17 reglas cubren campos requeridos, URL, fechas, sueldo, empresa, "
        "ubicación, modalidad, asistencia, carreras, duplicados, habilidades, "
        "timestamp y UTF-8. Las reglas críticas (R02, R03, R13, R16, R17) deben "
        "estar en cero para publicar un snapshot."
    )
    _table(
        doc,
        ["Regla", "Descripción", "Severidad"],
        [
            ["R02", "URL única", "crítica"],
            ["R03", "URL absoluta válida", "crítica"],
            ["R13", "Al menos una carrera", "crítica"],
            ["R16", "Timestamp de captura", "crítica"],
            ["R17", "UTF-8 válido y normalizado", "crítica"],
            ["R14", "Duplicado título + empresa + vencimiento", "advertencia"],
        ],
        widths=[2.0, 10.5, 3.0],
    )
    _caption(doc, "Tabla 2. Reglas críticas y regla de duplicados auditables.")

    doc.add_heading("3. Hallazgos", level=1)
    doc.add_heading("3.1 Subvención", level=2)
    doc.add_paragraph(
        f"Se analizaron {salary['count']} ofertas con monto entre S/ 1 y S/ 12,000. "
        f"La media es {_money(salary['mean'])}, la mediana {_money(salary['median'])} "
        f"y el percentil 90 {_money(salary['p90'])}. La moda es {_money(salary['mode'])} "
        f"({_pct(salary['modal_share'])} de los casos), lo que muestra una subvención "
        "fuertemente estandarizada. La media supera a la mediana por la cola derecha; "
        "por eso el dashboard prioriza mediana y percentiles."
    )
    doc.add_picture(str(ANALYTICS / "salary_distribution.png"), width=Cm(15.8))
    _caption(doc, "Figura 1. Distribución de la subvención y comparación por asistencia.")

    doc.add_heading("3.2 Habilidades", level=2)
    doc.add_paragraph(
        f"Excel aparece en {insights['skills']['excel_offers']} ofertas, Power BI en "
        f"{insights['skills']['power_bi_offers']}, SQL en 42 y Python en 36. La "
        "tabla carrera × habilidad es exploratoria: una oferta puede declarar varias "
        "carreras y habilidades, por lo que las celdas no son independientes."
    )
    doc.add_picture(str(ANALYTICS / "skill_demand.png"), width=Cm(15.8))
    _caption(doc, "Figura 2. Top 10 de habilidades solicitadas.")

    doc.add_heading("3.3 Empresas y concentración", level=2)
    doc.add_paragraph(
        f"El top 10 concentra el {_pct(companies['top10_share'])} de las ofertas. "
        f"El HHI es {companies['hhi']:.3f}, el número efectivo de empresas "
        f"{companies['effective_number']:.1f} y el Gini {companies['gini']:.2f}. "
        "La concentración es alta y debe leerse junto con el tamaño del snapshot."
    )
    doc.add_picture(str(ANALYTICS / "company_concentration.png"), width=Cm(12.5))
    _caption(doc, "Figura 3. Curva de Lorenz de la participación de ofertas por empresa.")

    doc.add_heading("3.4 Serie semanal y vencimientos", level=2)
    doc.add_paragraph(
        f"La serie cubre {weekly['weeks']} semanas. La última semana registra "
        f"{weekly['last_value']:.0f} ofertas y la media de las últimas cuatro es "
        f"{weekly['last_4_mean']:.0f}. El pronóstico lineal a dos semanas es "
        f"{weekly['forecast_next_2'][0]:.0f} y {weekly['forecast_next_2'][1]:.0f}; "
        f"el backtest de cuatro semanas da MAE={weekly['backtest_mae']:.1f} frente "
        f"a {weekly['baseline_mae']:.1f} del baseline naive. "
        "Es una referencia, no un modelo de producción."
    )
    doc.add_picture(str(ANALYTICS / "weekly_trend.png"), width=Cm(15.8))
    _caption(doc, "Figura 4. Ofertas por semana, media móvil y tendencia a dos semanas.")
    doc.add_paragraph(
        f"El snapshot tiene {deadlines['expiring_soon']} ofertas por vencer, "
        f"{deadlines['active']} vigentes y {deadlines['expired']} vencidas. La mediana "
        f"de días para vencer es {deadlines['median_days_to_deadline']:.0f}. La presión "
        "de vencimientos es el hallazgo más accionable para un estudiante."
    )

    doc.add_heading("4. Evidencia técnica", level=1)
    doc.add_heading("4.1 SQL analítico", level=2)
    doc.add_paragraph(
        "Las vistas y funciones de sql/analytics cubren ranking de empresas, "
        "percentiles de subvención, media móvil semanal, demanda de habilidades, "
        "duplicados auditables, calidad por empresa y participación por estado. "
        "El benchmark replica la tabla 1,000 veces para comparar el plan antes y "
        "después de un índice compuesto."
    )
    _table(
        doc,
        ["Consulta", "Filas", "Tiempo (ms)"],
        [
            [name.replace("_", " "), str(sql["row_counts"][name]), f"{sql['timings_ms'][name]:.2f}"]
            for name in list(sql["row_counts"])[:8]
        ],
        widths=[8.0, 3.0, 4.0],
    )
    _caption(doc, "Tabla 3. Consultas ejecutadas contra el snapshot live.")

    doc.add_heading("4.2 Excel y Power BI", level=2)
    doc.add_paragraph(
        "El libro base conserva 8 hojas y el panel analítico agrega tablas largas de "
        "habilidades y carreras, tablas dinámicas, gráficos, Power Query y macros. "
        "El modelo Power BI usa un parámetro DataFolder, medidas DAX, RLS y un "
        "reporte bilingüe de 7 páginas. Los artefactos se regeneran con scripts y "
        "se validan con pruebas de estructura."
    )

    doc.add_heading("5. Limitaciones", level=1)
    for text in (
        "Una sola fecha de corte: no hay serie histórica de ofertas ni de subvenciones.",
        "La subvención faltante no es aleatoria; comparar con y sin monto puede sesgar.",
        "Una oferta puede pertenecer a varias carreras y habilidades, por lo que las pruebas de asociación son exploratorias.",
        "El pronóstico lineal se valida con cuatro semanas; no captura estacionalidad.",
        "Los avisos son datos públicos de terceros; no se verifica su veracidad.",
        "El benchmark de índice usa una tabla sintética; no modifica el modelo.",
    ):
        doc.add_paragraph(text, style="List Bullet")

    doc.add_heading("6. Reproducibilidad", level=1)
    doc.add_paragraph(
        "El pipeline se ejecuta con docker compose up -d db y python -m practilizate "
        "run --source fixtures --as-of 2026-10-29. El análisis se regenera con "
        "python scripts/run_market_analysis.py; el SQL con python "
        "scripts/run_sql_analytics.py; y este informe con python scripts/build_reports.py."
    )
    doc.add_paragraph(
        "Fuente: practicas.pe. Practilizate no está afiliado al sitio. Solo se "
        "publican campos públicos y agregados; no se incluyen datos personales."
    )

    doc.save(DOCX_PATH)


def _slide_title(slide, title: str, subtitle: str = "") -> None:
    box = slide.shapes.add_textbox(Inches(0.7), Inches(0.45), Inches(11.9), Inches(0.8))
    frame = box.text_frame
    frame.text = title
    paragraph = frame.paragraphs[0]
    paragraph.font.size = PptPt(30)
    paragraph.font.bold = True
    paragraph.font.color.rgb = PPT_NAVY
    if subtitle:
        sub = slide.shapes.add_textbox(Inches(0.7), Inches(1.2), Inches(11.9), Inches(0.5))
        frame = sub.text_frame
        frame.text = subtitle
        frame.paragraphs[0].font.size = PptPt(13)
        frame.paragraphs[0].font.color.rgb = PPT_GREY


def _footer(slide, number: int) -> None:
    box = slide.shapes.add_textbox(Inches(0.7), Inches(7.05), Inches(11.9), Inches(0.3))
    frame = box.text_frame
    frame.text = f"Practilizate · snapshot público de practicas.pe · {number}"
    frame.paragraphs[0].font.size = PptPt(9)
    frame.paragraphs[0].font.color.rgb = PPT_GREY


def _bullet_box(
    slide, left: float, top: float, width: float, height: float, bullets: list[str], size: int = 16
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    for index, text in enumerate(bullets):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = text
        paragraph.level = 0
        paragraph.font.size = PptPt(size)
        paragraph.font.color.rgb = PPT_NAVY if index == 0 else PPT_GREY
        paragraph.space_after = PptPt(8)
    return box


def _kpi(slide, left: float, top: float, width: float, value: str, label: str) -> None:
    shape = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(1.2))
    shape.fill.solid()
    shape.fill.fore_color.rgb = PPT_LIGHT
    shape.line.color.rgb = PPT_LIGHT
    frame = shape.text_frame
    frame.text = value
    frame.paragraphs[0].font.size = PptPt(24)
    frame.paragraphs[0].font.bold = True
    frame.paragraphs[0].font.color.rgb = PPT_NAVY
    frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    paragraph = frame.add_paragraph()
    paragraph.text = label
    paragraph.font.size = PptPt(10)
    paragraph.font.color.rgb = PPT_GREY
    paragraph.alignment = PP_ALIGN.CENTER


def build_pptx(insights: dict, sql: dict) -> None:
    snapshot = insights["snapshot"]
    salary = insights["salary"]
    quality = insights["quality"]
    companies = insights["companies"]
    weekly = insights["weekly"]
    deadlines = insights["deadlines"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def new_slide():
        return prs.slides.add_slide(blank)

    slide = new_slide()
    title = slide.shapes.add_textbox(Inches(0.9), Inches(2.1), Inches(11.5), Inches(1.2))
    frame = title.text_frame
    frame.text = "Practilizate"
    frame.paragraphs[0].font.size = PptPt(54)
    frame.paragraphs[0].font.bold = True
    frame.paragraphs[0].font.color.rgb = PPT_NAVY
    subtitle = slide.shapes.add_textbox(Inches(0.9), Inches(3.3), Inches(10.5), Inches(0.8))
    frame = subtitle.text_frame
    frame.text = "Del aviso público al producto de datos"
    frame.paragraphs[0].font.size = PptPt(26)
    frame.paragraphs[0].font.color.rgb = PPT_BLUE
    meta = slide.shapes.add_textbox(Inches(0.9), Inches(4.4), Inches(10.5), Inches(1.2))
    frame = meta.text_frame
    frame.text = (
        f"Snapshot {snapshot['as_of'][:10]} · {snapshot['offers']} ofertas · "
        f"{snapshot['companies']} empresas\n"
        "Pipeline reproducible · calidad medible · Power BI + Excel + SQL"
    )
    frame.paragraphs[0].font.size = PptPt(15)
    frame.paragraphs[0].font.color.rgb = PPT_GREY

    slide = new_slide()
    _slide_title(
        slide, "El problema", "Los estudiantes postulan sin una vista comparable del mercado"
    )
    _bullet_box(
        slide,
        0.9,
        1.9,
        5.3,
        4.8,
        [
            "¿Qué habilidades se piden por carrera?",
            "¿Qué empresas publican más ofertas?",
            "¿Qué subvenciones y vencimientos enfrentan?",
            "¿Qué tan completa es la información publicada?",
        ],
        size=18,
    )
    _kpi(slide, 6.7, 1.9, 2.5, f"{snapshot['offers']}", "ofertas")
    _kpi(slide, 9.5, 1.9, 2.5, f"{snapshot['companies']}", "empresas")
    _kpi(slide, 6.7, 3.4, 2.5, f"{snapshot['careers']}", "carreras")
    _kpi(slide, 9.5, 3.4, 2.5, f"{snapshot['skills']}", "habilidades")
    _footer(slide, 2)

    slide = new_slide()
    _slide_title(slide, "Pipeline", "Cinco etapas con contratos, caché y artefactos verificables")
    steps = ["ingest", "normalize", "quality", "load", "export"]
    for index, step in enumerate(steps):
        left = 0.8 + index * 2.45
        shape = slide.shapes.add_shape(1, Inches(left), Inches(2.4), Inches(2.1), Inches(1.1))
        shape.fill.solid()
        shape.fill.fore_color.rgb = PPT_NAVY if index % 2 == 0 else PPT_BLUE
        shape.line.color.rgb = PPT_NAVY
        frame = shape.text_frame
        frame.text = step
        frame.paragraphs[0].font.size = PptPt(18)
        frame.paragraphs[0].font.bold = True
        frame.paragraphs[0].font.color.rgb = PPT_WHITE
        frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        if index < len(steps) - 1:
            arrow = slide.shapes.add_textbox(
                Inches(left + 2.0), Inches(2.7), Inches(0.5), Inches(0.4)
            )
            frame = arrow.text_frame
            frame.text = "→"
            frame.paragraphs[0].font.size = PptPt(24)
            frame.paragraphs[0].font.color.rgb = PPT_GREY
    _bullet_box(
        slide,
        0.9,
        4.2,
        11.6,
        2.2,
        [
            "Datos públicos, sin PII, con caché y rate limit.",
            "17 reglas de calidad; las críticas detienen la publicación.",
            "Modelo estrella en PostgreSQL y salidas locales: CSV, Excel, HTML, Power BI.",
        ],
        size=15,
    )
    _footer(slide, 3)

    slide = new_slide()
    _slide_title(slide, "Cobertura y calidad", "Un snapshot trazable, no una captura manual")
    _kpi(slide, 0.9, 1.9, 3.2, f"{quality['mean']:.1%}", "calidad media")
    _kpi(slide, 4.5, 1.9, 3.2, f"{snapshot['salary_coverage']:.1%}", "declara subvención")
    _kpi(slide, 8.1, 1.9, 3.2, f"{deadlines['expiring_soon']}", "por vencer")
    _bullet_box(
        slide,
        0.9,
        3.8,
        11.6,
        2.4,
        [
            "0 reglas críticas fallidas en el snapshot de referencia.",
            f"{snapshot['careers']} carreras y {snapshot['skills']} habilidades detectadas.",
            "Cada oferta conserva URL, fuente y fecha de captura.",
            "El E2E corre con PostgreSQL y fixtures; nunca contra el sitio público.",
        ],
        size=16,
    )
    _footer(slide, 4)

    slide = new_slide()
    _slide_title(
        slide, "Subvención", f"Mediana {_money(salary['median'])} · P90 {_money(salary['p90'])}"
    )
    slide.shapes.add_picture(
        str(ANALYTICS / "salary_distribution.png"), Inches(0.7), Inches(1.8), width=Inches(8.4)
    )
    _bullet_box(
        slide,
        9.2,
        1.9,
        3.5,
        4.8,
        [
            f"{salary['count']} ofertas con monto.",
            f"{salary['modal_share']:.0%} declara exactamente {_money(salary['mode'])}.",
            f"Media {_money(salary['mean'])} > mediana: cola derecha.",
            f"{salary['outliers']} outliers IQR.",
        ],
        size=13,
    )
    _footer(slide, 5)

    slide = new_slide()
    _slide_title(slide, "Habilidades", "Excel y Power BI son las herramientas más transversales")
    slide.shapes.add_picture(
        str(ANALYTICS / "skill_demand.png"), Inches(0.7), Inches(1.7), width=Inches(8.2)
    )
    _bullet_box(
        slide,
        9.1,
        1.9,
        3.6,
        4.8,
        [
            f"Excel: {insights['skills']['excel_offers']} ofertas.",
            f"Power BI: {insights['skills']['power_bi_offers']}.",
            "SQL: 42 · Python: 36.",
            "La asociación carrera × habilidad es exploratoria.",
        ],
        size=14,
    )
    _footer(slide, 6)

    slide = new_slide()
    _slide_title(
        slide,
        "Concentración",
        f"Top 10 = {companies['top10_share']:.1%} · Gini {companies['gini']:.2f}",
    )
    slide.shapes.add_picture(
        str(ANALYTICS / "company_concentration.png"), Inches(0.7), Inches(1.8), width=Inches(7.6)
    )
    _bullet_box(
        slide,
        8.6,
        1.9,
        4.1,
        4.8,
        [
            f"HHI {companies['hhi']:.3f}.",
            f"Número efectivo {companies['effective_number']:.1f}.",
            "SUNAT, CLARO y CAJA HUANCAYO lideran el volumen.",
            "La concentración debe leerse junto al tamaño del snapshot.",
        ],
        size=13,
    )
    _footer(slide, 7)

    slide = new_slide()
    _slide_title(slide, "Serie semanal", "La última semana concentra la mayor parte del snapshot")
    slide.shapes.add_picture(
        str(ANALYTICS / "weekly_trend.png"), Inches(0.7), Inches(1.8), width=Inches(8.6)
    )
    _bullet_box(
        slide,
        9.4,
        1.9,
        3.3,
        4.8,
        [
            f"Última semana: {weekly['last_value']:.0f}.",
            f"Media 4 semanas: {weekly['last_4_mean']:.0f}.",
            f"Pronóstico: {weekly['forecast_next_2'][0]:.0f} y {weekly['forecast_next_2'][1]:.0f}.",
            f"Backtest MAE {weekly['backtest_mae']:.1f}.",
        ],
        size=13,
    )
    _footer(slide, 8)

    slide = new_slide()
    _slide_title(slide, "Evidencia analítica", "SQL, Excel y Power BI se regeneran con scripts")
    _bullet_box(
        slide,
        0.9,
        1.9,
        5.7,
        4.8,
        [
            "SQL: ranking, percentiles, media móvil, duplicados y auditoría.",
            "Benchmark: 31 ms → 0.08 ms con índice compuesto en 389k filas.",
            "Excel: tablas dinámicas, Power Query, macros y panel.",
            "Power BI: DAX, RLS, tabla de fechas y 7 páginas.",
        ],
        size=15,
    )
    slide.shapes.add_picture(
        str(ANALYTICS / "company_concentration.png"), Inches(6.9), Inches(2.0), width=Inches(5.4)
    )
    _footer(slide, 9)

    slide = new_slide()
    _slide_title(slide, "Limitaciones", "Lo que el snapshot no puede responder")
    _bullet_box(
        slide,
        0.9,
        1.9,
        11.6,
        4.6,
        [
            "Una sola fecha de corte: no hay serie histórica ni estacionalidad.",
            "La subvención faltante no es aleatoria.",
            "Una oferta puede tener varias carreras y habilidades; las pruebas son exploratorias.",
            "El pronóstico lineal se valida con cuatro semanas.",
            "Los avisos son de terceros y no se verifica su veracidad.",
        ],
        size=18,
    )
    _footer(slide, 10)

    slide = new_slide()
    _slide_title(
        slide,
        "Cierre",
        "Un proyecto defendible: datos públicos, proceso reproducible y límites claros",
    )
    _bullet_box(
        slide,
        0.9,
        2.0,
        11.6,
        3.8,
        [
            f"{snapshot['offers']} ofertas · {snapshot['companies']} empresas · {snapshot['careers']} carreras.",
            "Pipeline E2E, SQL analítico, Excel, Power BI, Word y PowerPoint.",
            "Código, artefactos y documentación en el repositorio.",
            "Siguiente paso: ampliar la serie histórica y el léxico de habilidades.",
        ],
        size=18,
    )
    _footer(slide, 11)

    notes = [
        "Apertura: Practilizate convierte avisos públicos en un producto de datos reproducible.",
        "El problema: el estudiante no tiene una vista comparable del mercado.",
        "Pipeline: cada etapa tiene un contrato y un artefacto verificable.",
        "Cobertura: 389 ofertas, 83 empresas y 97.7% de calidad; cero reglas críticas.",
        "Subvención: la mediana es más robusta que la media por la cola derecha.",
        "Habilidades: Excel y Power BI dominan; SQL y Python son diferenciadores.",
        "Concentración: el top 10 explica 58.4% de las ofertas.",
        "Serie semanal: la última semana concentra el snapshot; el pronóstico es referencial.",
        "Evidencia técnica: SQL, Excel y Power BI se regeneran con scripts.",
        "Limitaciones: el snapshot no permite inferir causalidad ni estacionalidad.",
        "Cierre: el valor está en el proceso reproducible y en los límites explícitos.",
    ]
    for slide, note in zip(prs.slides, notes, strict=False):
        slide.notes_slide.notes_text_frame.text = note

    prs.save(PPTX_PATH)


def verify() -> dict:
    doc = Document(DOCX_PATH)
    prs = Presentation(PPTX_PATH)
    check = {
        "docx": {
            "path": str(DOCX_PATH.relative_to(PROJECT_ROOT)),
            "size_bytes": DOCX_PATH.stat().st_size,
            "paragraphs": len(doc.paragraphs),
            "tables": len(doc.tables),
            "inline_shapes": len(doc.inline_shapes),
            "sections": len(doc.sections),
            "sha256": hashlib.sha256(DOCX_PATH.read_bytes()).hexdigest(),
        },
        "pptx": {
            "path": str(PPTX_PATH.relative_to(PROJECT_ROOT)),
            "size_bytes": PPTX_PATH.stat().st_size,
            "slides": len(prs.slides),
            "shapes": sum(len(slide.shapes) for slide in prs.slides),
            "notes": sum(
                1
                for slide in prs.slides
                if slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip()
            ),
            "sha256": hashlib.sha256(PPTX_PATH.read_bytes()).hexdigest(),
        },
    }
    CHECK_PATH.parent.mkdir(parents=True, exist_ok=True)
    CHECK_PATH.write_text(
        json.dumps(check, ensure_ascii=False, indent=2),
        encoding="utf-8",
        newline="\n",
    )
    return check


def main() -> None:
    insights = load_insights()
    sql = load_sql()
    build_docx(insights, sql)
    build_pptx(insights, sql)
    check = verify()
    print(f"OK: {DOCX_PATH}")
    print(f"OK: {PPTX_PATH}")
    print(
        f"docx paragraphs={check['docx']['paragraphs']} tables={check['docx']['tables']} "
        f"shapes={check['docx']['inline_shapes']}; "
        f"pptx slides={check['pptx']['slides']} shapes={check['pptx']['shapes']}"
    )
    print(f"OK: {CHECK_PATH}")


if __name__ == "__main__":
    main()
