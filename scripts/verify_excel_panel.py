"""Verify the generated Excel analytics panel.

Requires Excel Desktop and pywin32 on Windows. The check is read-only and
writes a JSON artifact with the workbook structure.

Usage:
    python scripts/verify_excel_panel.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

import win32com.client as win32
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_WORKBOOK = PROJECT_ROOT / "data" / "processed" / "practilizate_analitica.xlsm"
DEFAULT_OUTPUT = PROJECT_ROOT / "artifacts" / "analytics" / "excel_panel_verify.json"


def verify(workbook_path: Path, output_path: Path) -> dict:
    if not workbook_path.is_file():
        raise FileNotFoundError(workbook_path)

    with zipfile.ZipFile(workbook_path) as archive:
        has_vba = "xl/vbaProject.bin" in archive.namelist()

    app = win32.DispatchEx("Excel.Application")
    app.Visible = False
    app.DisplayAlerts = False
    app.ScreenUpdating = False
    try:
        workbook = app.Workbooks.Open(str(workbook_path.resolve()), ReadOnly=True, UpdateLinks=0)
        try:
            sheets = [sheet.Name for sheet in workbook.Worksheets]
            pivot_count = workbook.PivotCaches().Count
            query_count = workbook.Queries.Count
            slicer_count = workbook.SlicerCaches.Count
            slicer_caches = [cache.Name for cache in workbook.SlicerCaches]
            chart_count = sum(
                1 for shape in workbook.Worksheets("Graficos").Shapes if shape.HasChart
            )
        finally:
            workbook.Close(SaveChanges=False)
    finally:
        app.Quit()
        del app

    screenshot = PROJECT_ROOT / "docs" / "assets" / "excel-dashboard.png"
    screenshot_size = None
    if screenshot.is_file():
        with Image.open(screenshot) as image:
            screenshot_size = list(image.size)

    result = {
        "workbook": str(workbook_path.relative_to(PROJECT_ROOT)),
        "sha256": hashlib.sha256(workbook_path.read_bytes()).hexdigest(),
        "sheets": sheets,
        "sheet_count": len(sheets),
        "pivot_caches": int(pivot_count),
        "queries": int(query_count),
        "slicer_caches": int(slicer_count),
        "slicer_names": slicer_caches,
        "charts": int(chart_count),
        "vba_project": has_vba,
        "screenshot": str(screenshot.relative_to(PROJECT_ROOT)) if screenshot.is_file() else None,
        "screenshot_size": screenshot_size,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8",
        newline="\n",
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, default=DEFAULT_WORKBOOK)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    result = verify(args.workbook, args.output)
    print(
        f"OK: {args.output} sheets={result['sheet_count']} "
        f"pivots={result['pivot_caches']} queries={result['queries']} "
        f"slicers={result['slicer_caches']} charts={result['charts']} "
        f"vba={result['vba_project']}"
    )


if __name__ == "__main__":
    main()
