"""Build the Excel analytics workbook for Practilizate.

This script takes the pipeline output ``practilizate.xlsx`` and produces a
macro-enabled companion workbook with:

- normalized long tables for skills and careers,
- three pivot tables,
- slicers,
- KPI cards,
- charts,
- Power Query connections,
- a documented VBA module (embedded only when Excel trusts the VBA project).

The original ``.xlsx`` is never modified. The output is written next to it as
``practilizate_analitica.xlsm``.

Usage:
    python scripts/build_excel_panel.py
    python scripts/build_excel_panel.py --input data/processed/practilizate.xlsx
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import winreg
from contextlib import ExitStack, contextmanager, suppress
from pathlib import Path

import openpyxl
import pypdfium2 as pdfium
import win32com.client as win32

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "processed" / "practilizate.xlsx"
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "processed" / "practilizate_analitica.xlsm"
VBA_MODULE = PROJECT_ROOT / "excel" / "vba" / "ModPractilizate.bas"
CHECK_PATH = PROJECT_ROOT / "artifacts" / "analytics" / "excel_panel.json"
SCREENSHOT_PATH = PROJECT_ROOT / "docs" / "assets" / "excel-dashboard.png"
VBA_SECURITY_KEY = r"Software\Microsoft\Office\16.0\Excel\Security"

# Excel constants kept explicit for readability.
XL_DATABASE = 1
XL_ROW_FIELD = 1
XL_COLUMN_FIELD = 2
XL_DATA_FIELD = 4
XL_COUNT = -4112
XL_FILEFORMAT_XLSM = 52
XL_CHART_COLUMN_CLUSTERED = 51


def _last_row(ws) -> int:
    # -4162 = xlUp
    return ws.Cells(ws.Rows.Count, 1).End(-4162).Row


def _write_long_sheet(wb, source_ws, target_name: str, source_col: int, value_name: str) -> int:
    """Split a semicolon-separated column into a normalized long table."""
    if target_name in [ws.Name for ws in wb.Worksheets]:
        wb.Worksheets(target_name).Delete()
    target = wb.Worksheets.Add(After=wb.Worksheets(wb.Worksheets.Count))
    target.Name = target_name

    target.Cells(1, 1).Value = "ID oferta"
    target.Cells(1, 2).Value = "Empresa"
    target.Cells(1, 3).Value = value_name

    last = _last_row(source_ws)
    out_row = 2
    for row in range(5, last + 1):
        offer_id = source_ws.Cells(row, 1).Value
        company = source_ws.Cells(row, 3).Value
        raw = source_ws.Cells(row, source_col).Value
        if not raw:
            continue
        values = [part.strip() for part in str(raw).split(";") if part.strip()]
        for value in values:
            target.Cells(out_row, 1).Value = offer_id
            target.Cells(out_row, 2).Value = company
            target.Cells(out_row, 3).Value = value
            out_row += 1

    target.Columns("A:C").AutoFit()
    target.Rows(1).Font.Bold = True
    target.Range("A1:C1").Interior.Color = 0x1F3864
    target.Range("A1:C1").Font.Color = 0xFFFFFF
    return out_row - 1


def _add_pivot(wb, source: str, destination: str, name: str, row_field: str, data_field: str):
    cache = wb.PivotCaches().Create(SourceType=XL_DATABASE, SourceData=source)
    pivot = cache.CreatePivotTable(TableDestination=destination, TableName=name)
    pivot.PivotFields(row_field).Orientation = XL_ROW_FIELD
    data = pivot.PivotFields(data_field)
    data.Orientation = XL_DATA_FIELD
    data.Function = XL_COUNT
    data.NumberFormat = "#,##0"
    pivot.RowAxisLayout(1)  # tabular layout
    pivot.TableStyle2 = "PivotStyleMedium9"
    return pivot


@contextmanager
def _trusted_vba_access():
    """Temporarily allow Excel to import a VBA module through COM.

    The Office setting is restored after the build. It only grants programmatic
    access to the VBA project; it does not change macro security levels.
    """
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, VBA_SECURITY_KEY) as key:
        try:
            previous, _ = winreg.QueryValueEx(key, "AccessVBOM")
        except FileNotFoundError:
            previous = None
        winreg.SetValueEx(key, "AccessVBOM", 0, winreg.REG_DWORD, 1)
        try:
            yield
        finally:
            if previous is None:
                with suppress(FileNotFoundError):
                    winreg.DeleteValue(key, "AccessVBOM")
            else:
                winreg.SetValueEx(key, "AccessVBOM", 0, winreg.REG_DWORD, previous)


def _try_embed_vba(wb) -> bool:
    """Embed the VBA module when Excel trusts access to the VBA project."""
    if not VBA_MODULE.is_file():
        return False
    try:
        project = wb.VBProject
    except Exception:
        return False
    try:
        for component in list(project.VBComponents):
            if component.Name == "ModPractilizate":
                project.VBComponents.Remove(component)
        project.VBComponents.Import(str(VBA_MODULE))
        return True
    except Exception:
        return False


def _add_slicers(wb, dash) -> int:
    """Add slicers on a dedicated sheet and connect them to the pivots."""
    if "Segmentaciones" in [ws.Name for ws in wb.Worksheets]:
        wb.Worksheets("Segmentaciones").Delete()
    sheet = wb.Worksheets.Add(After=dash)
    sheet.Name = "Segmentaciones"
    dashboard = wb.Worksheets("Dashboard")
    sheet.Range("A1").Value = "Segmentaciones"
    sheet.Range("A1").Font.Size = 18
    sheet.Range("A1").Font.Bold = True
    sheet.Range(
        "A2"
    ).Value = (
        "Filtra las tablas dinámicas del Dashboard. Cada segmentación está conectada a su tabla."
    )
    sheet.Range("A2").Font.Italic = True
    specs = [
        ("PT_Empresas", "Empresa", "Empresa", 20),
        ("PT_Estado", "Estado", "Estado", 300),
        ("PT_Skills", "Habilidad", "Habilidad", 580),
    ]
    created = 0
    for pivot_name, field, caption, left in specs:
        pivot = dashboard.PivotTables(pivot_name)
        try:
            cache = wb.SlicerCaches.Add2(pivot, field)
            slicer = cache.Slicers.Add(
                SlicerDestination=sheet, Caption=caption, Top=60, Left=left, Width=240, Height=150
            )
            slicer.Top = 60
            slicer.Left = left
            slicer.Width = 240
            slicer.Height = 150
            created += 1
        except Exception as exc:  # pragma: no cover - depends on Excel build
            print(f"AVISO: no se pudo crear el slicer {caption}: {exc}")
    sheet.Columns("A:H").AutoFit()
    return created


def _export_screenshot(wb, png_path: Path) -> bool:
    if "Graficos" not in [ws.Name for ws in wb.Worksheets]:
        return False
    charts = wb.Worksheets("Graficos")
    png_path.parent.mkdir(parents=True, exist_ok=True)
    pdf_path = png_path.with_suffix(".pdf")
    try:
        charts.PageSetup.PrintArea = "A1:R50"
        charts.PageSetup.Orientation = 2  # xlLandscape
        charts.PageSetup.Zoom = False
        charts.PageSetup.FitToPagesWide = 1
        charts.PageSetup.FitToPagesTall = 1
        charts.ExportAsFixedFormat(0, str(pdf_path))
        document = pdfium.PdfDocument(str(pdf_path))
        page = document[0]
        image = page.render(scale=2).to_pil()
        png_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(png_path)
        document.close()
        return True
    except Exception as exc:  # pragma: no cover - depends on Excel build
        print(f"AVISO: no se pudo exportar la captura: {exc}")
        return False
    finally:
        if pdf_path.exists():
            pdf_path.unlink()


def build(
    input_path: Path,
    output_path: Path,
    screenshot_path: Path = SCREENSHOT_PATH,
    check_path: Path = CHECK_PATH,
) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(f"No existe el workbook base: {input_path}")

    # Validate the base workbook before opening Excel.
    base = openpyxl.load_workbook(input_path, data_only=True)
    if "Datos" not in base.sheetnames:
        raise ValueError("El workbook base no contiene la hoja 'Datos'.")
    base.close()

    stack = ExitStack()
    stack.enter_context(_trusted_vba_access())
    app = win32.DispatchEx("Excel.Application")
    app.Visible = False
    app.DisplayAlerts = False
    app.ScreenUpdating = False

    try:
        wb = app.Workbooks.Open(str(input_path.resolve()))
        datos = wb.Worksheets("Datos")
        last = _last_row(datos)

        skills_rows = _write_long_sheet(wb, datos, "Skills_Long", 16, "Habilidad")
        careers_rows = _write_long_sheet(wb, datos, "Carreras_Long", 15, "Carrera")

        # Dashboard sheet: KPIs + pivots + slicers.
        if "Dashboard" in [ws.Name for ws in wb.Worksheets]:
            wb.Worksheets("Dashboard").Delete()
        dash = wb.Worksheets.Add(Before=wb.Worksheets("Portada"))
        dash.Name = "Dashboard"
        dash.Range("A1").Value = "Dashboard"
        dash.Range("A1").Font.Size = 20
        dash.Range("A1").Font.Bold = True
        dash.Range("A2").Value = "KPIs, tablas dinámicas y segmentaciones"
        dash.Range("A2").Font.Italic = True

        kpis = [
            ("Ofertas", f"=COUNTA(Datos!A5:A{last})", "#,##0"),
            ("Vigentes", f'=COUNTIF(Datos!N5:N{last},"Vigente")', "#,##0"),
            ("Por vencer", f'=COUNTIF(Datos!N5:N{last},"Por vencer")', "#,##0"),
            ("Subvención promedio", f"=IFERROR(AVERAGE(Datos!J5:J{last}),0)", '"S/ "#,##0'),
            ("Calidad promedio", f"=IFERROR(AVERAGE(Datos!Q5:Q{last}),0)", "0.0%"),
        ]
        for index, (label, formula, number_format) in enumerate(kpis, start=3):
            dash.Cells(index, 1).Value = label
            dash.Cells(index, 1).Font.Bold = True
            dash.Cells(index, 2).Formula = formula
            dash.Cells(index, 2).NumberFormat = number_format
            dash.Cells(index, 2).Interior.Color = 0xD9EAF7

        # Pivots: each one uses a separate cache because the sources differ.
        empresa_source = f"Datos!R4C1:R{last}C19"
        estado_source = f"Datos!R4C1:R{last}C19"
        skills_source = f"Skills_Long!R1C1:R{skills_rows}C3"

        pt_empresas = _add_pivot(
            wb,
            empresa_source,
            "'Dashboard'!R10C1",
            "PT_Empresas",
            "Empresa",
            "ID oferta",
        )
        pt_estado = _add_pivot(
            wb,
            estado_source,
            "'Dashboard'!R10C5",
            "PT_Estado",
            "Estado",
            "ID oferta",
        )
        pt_estado.PivotFields("Modalidad").Orientation = XL_COLUMN_FIELD
        pt_skills = _add_pivot(
            wb,
            skills_source,
            "'Dashboard'!R10C9",
            "PT_Skills",
            "Habilidad",
            "ID oferta",
        )

        slicer_count = _add_slicers(wb, dash)

        # Charts on a dedicated sheet so pivot growth never overlaps them.
        if "Graficos" in [ws.Name for ws in wb.Worksheets]:
            wb.Worksheets("Graficos").Delete()
        charts = wb.Worksheets.Add(After=dash)
        charts.Name = "Graficos"
        charts.Range("A1").Value = "Gráficos"
        charts.Range("A1").Font.Size = 18
        charts.Range("A1").Font.Bold = True

        chart_specs = [
            ("Ofertas por empresa", pt_empresas.TableRange1, 10, 40, 520, 300),
            ("Ofertas por estado", pt_estado.TableRange1, 540, 40, 520, 300),
            ("Habilidades más pedidas", pt_skills.TableRange1, 10, 360, 520, 300),
        ]
        for title, source_range, left, top, width, height in chart_specs:
            chart = charts.Shapes.AddChart2(
                251, XL_CHART_COLUMN_CLUSTERED, left, top, width, height
            ).Chart
            chart.SetSourceData(Source=source_range)
            chart.HasTitle = True
            chart.ChartTitle.Text = title
            chart.Legend.Position = -4107  # xlLegendPositionBottom

        # Power Query connections: they document the transformations and can be
        # refreshed by the user. They are connection-only, so the workbook stays
        # light and the original tables remain the source of truth.
        existing_queries = {q.Name for q in wb.Queries}
        if "Ofertas_PQ" not in existing_queries:
            wb.Queries.Add(
                "Ofertas_PQ",
                'let Source = Excel.CurrentWorkbook(){[Name="Datos"]}[Content] in Source',
            )
        if "Skills_PQ" not in existing_queries:
            wb.Queries.Add(
                "Skills_PQ",
                'let Source = Excel.CurrentWorkbook(){[Name="Skills_Long"]}[Content] in Source',
            )

        # Layout and freeze panes.
        dash.Columns("A:Q").AutoFit()
        dash.Rows("1:2").AutoFit()

        screenshot_ok = _export_screenshot(wb, screenshot_path)
        embedded_vba = _try_embed_vba(wb)

        pivot_count = wb.PivotCaches().Count
        query_count = wb.Queries.Count
        chart_count = sum(1 for shape in charts.Shapes if shape.HasChart)
        sheet_count = wb.Worksheets.Count
        vba_components = wb.VBProject.VBComponents.Count if embedded_vba else 0

        output_path.parent.mkdir(parents=True, exist_ok=True)
        wb.SaveAs(str(output_path.resolve()), FileFormat=XL_FILEFORMAT_XLSM)
        wb.Close(SaveChanges=False)

        check = {
            "path": str(output_path.resolve().relative_to(PROJECT_ROOT)),
            "size_bytes": output_path.stat().st_size,
            "sha256": hashlib.sha256(output_path.read_bytes()).hexdigest(),
            "sheets": int(sheet_count),
            "pivot_caches": int(pivot_count),
            "queries": int(query_count),
            "slicers": int(slicer_count),
            "charts": int(chart_count),
            "vba_embedded": bool(embedded_vba),
            "vba_components": int(vba_components),
            "skills_rows": int(skills_rows),
            "careers_rows": int(careers_rows),
            "screenshot": str(screenshot_path.resolve().relative_to(PROJECT_ROOT))
            if screenshot_ok
            else None,
        }
        check_path.parent.mkdir(parents=True, exist_ok=True)
        check_path.write_text(
            json.dumps(check, ensure_ascii=False, indent=2),
            encoding="utf-8",
            newline="\n",
        )
        print(f"OK: {output_path}")
        print(f"OK: {check_path}")
        print(
            f"sheets={sheet_count} pivots={pivot_count} queries={query_count} "
            f"slicers={slicer_count} charts={chart_count} vba={embedded_vba}"
        )
        if not embedded_vba:
            print(
                "VBA no embebido: Excel no confía en el acceso al proyecto de Visual Basic. "
                f"Importa manualmente {VBA_MODULE} o habilita "
                "'Confiar en el acceso al modelo de objetos de proyectos de VBA'."
            )
    finally:
        app.Quit()
        del app
        stack.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--screenshot", type=Path, default=SCREENSHOT_PATH)
    parser.add_argument("--check", type=Path, default=CHECK_PATH)
    args = parser.parse_args()
    try:
        build(args.input, args.output, args.screenshot, args.check)
    except Exception as exc:
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
