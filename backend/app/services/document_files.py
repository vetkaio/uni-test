import io
from decimal import Decimal

from docx import Document as WordDocument
from openpyxl import Workbook
from openpyxl.styles import Font

from backend.app.services.report_content import Cell, Money, Report


def _sheet_value(cell: Cell) -> object:
    return Decimal(cell.cents) / 100 if isinstance(cell, Money) else cell


def _text(cell: Cell) -> str:
    if isinstance(cell, Money):
        return f"{Decimal(cell.cents) / 100:,.2f}".replace(",", " ").replace(".", ",")
    if isinstance(cell, float):
        return f"{cell:.2f}".replace(".", ",")
    return str(cell)


def xlsx(report: Report) -> bytes:
    book = Workbook()
    book.remove(book.active)
    for table in report.tables:
        sheet = book.create_sheet(table.heading[:31])
        sheet.append([report.title])
        sheet["A1"].font = Font(bold=True, size=14)
        sheet.append([report.subtitle])
        sheet.append([])
        sheet.append(table.columns)
        for cell in sheet[4]:
            cell.font = Font(bold=True)
        for row in table.rows:
            sheet.append([_sheet_value(cell) for cell in row])
            for cell, value in zip(sheet[sheet.max_row], row, strict=True):
                if isinstance(value, Money):
                    cell.number_format = "#,##0.00"
        for letter in "ABCDE"[: len(table.columns)]:
            sheet.column_dimensions[letter].width = 28
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def docx(report: Report) -> bytes:
    document = WordDocument()
    document.add_heading(report.title, level=0)
    document.add_paragraph(report.subtitle)
    for table in report.tables:
        document.add_heading(table.heading, level=1)
        grid = document.add_table(rows=1, cols=len(table.columns))
        grid.style = "Table Grid"
        for cell, name in zip(grid.rows[0].cells, table.columns, strict=True):
            cell.text = name
            cell.paragraphs[0].runs[0].bold = True
        for row in table.rows:
            for cell, value in zip(grid.add_row().cells, row, strict=True):
                cell.text = _text(value)
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()
