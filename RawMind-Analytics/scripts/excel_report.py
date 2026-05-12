"""
excel_report.py
---------------
Generate a formatted Excel report from a DataFrame.
Uses openpyxl for styling — produces something
that looks like a human spent time on it.
"""

import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from pathlib import Path
from datetime import datetime


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "data" / "exports"


def make_border(style="thin"):
    s = Side(border_style=style)
    return Border(left=s, right=s, top=s, bottom=s)


def build_report(df: pd.DataFrame, title: str = "Analytics Report") -> Path:
    wb = Workbook()

    # ── Sheet 1: Summary ───────────────────────────────────
    ws = wb.active
    ws.title = "Summary"
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 18

    header_fill = PatternFill("solid", fgColor="1F3864")
    subheader_fill = PatternFill("solid", fgColor="2E75B6")
    alt_fill = PatternFill("solid", fgColor="EBF3FB")

    # Title row
    ws.merge_cells("A1:F1")
    title_cell = ws["A1"]
    title_cell.value = title
    title_cell.font = Font(name="Calibri", size=16, bold=True, color="FFFFFF")
    title_cell.fill = header_fill
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 36

    # Generated date
    ws.merge_cells("A2:F2")
    date_cell = ws["A2"]
    date_cell.value = f"Generated: {datetime.now().strftime('%B %d, %Y')}"
    date_cell.font = Font(name="Calibri", size=10, italic=True, color="FFFFFF")
    date_cell.fill = subheader_fill
    date_cell.alignment = Alignment(horizontal="right")
    ws.row_dimensions[2].height = 18

    # Column headers
    headers = list(df.columns)
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=4, column=col_idx, value=header.replace("_", " ").title())
        cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        cell.fill = subheader_fill
        cell.alignment = Alignment(horizontal="center")
        cell.border = make_border()
        ws.column_dimensions[get_column_letter(col_idx)].width = max(
            len(str(header)) + 4, 14
        )

    # Data rows
    for row_idx, row in enumerate(df.itertuples(index=False), start=5):
        fill = alt_fill if row_idx % 2 == 0 else PatternFill()
        for col_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill = fill
            cell.border = make_border()
            cell.font = Font(name="Calibri", size=10)
            if isinstance(value, float):
                cell.number_format = "#,##0.00"
            elif isinstance(value, int):
                cell.number_format = "#,##0"

    # ── Sheet 2: Raw Data ──────────────────────────────────
    ws2 = wb.create_sheet("Raw Data")
    ws2.sheet_view.showGridLines = True
    for col_idx, header in enumerate(df.columns, start=1):
        ws2.cell(row=1, column=col_idx, value=header).font = Font(bold=True)
    for row_idx, row in enumerate(df.itertuples(index=False), start=2):
        for col_idx, value in enumerate(row, start=1):
            ws2.cell(row=row_idx, column=col_idx, value=value)

    # ── Save ───────────────────────────────────────────────
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    out_path = OUTPUT_DIR / f"report_{timestamp}.xlsx"
    wb.save(out_path)
    print(f"Report saved: {out_path}")
    return out_path


if __name__ == "__main__":
    # Demo data
    np.random.seed(1)
    demo_df = pd.DataFrame({
        "region": ["North", "South", "East", "West", "Central"],
        "orders": [1240, 980, 1100, 760, 890],
        "revenue": [148200.0, 112600.0, 134500.0, 91200.0, 107800.0],
        "avg_order_value": [119.5, 114.9, 122.3, 120.0, 121.1],
        "return_rate": [0.032, 0.041, 0.028, 0.039, 0.035],
    })
    build_report(demo_df, title="Regional Sales Summary")
