from io import BytesIO

from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _download(buffer, content_type, filename):
    response = HttpResponse(buffer.getvalue(), content_type=content_type)
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


def excel(title, headers, rows, filename):
    book = Workbook()
    sheet = book.active
    sheet.title = title[:31]
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    for row in rows:
        sheet.append(row)
        for cell in sheet[sheet.max_row]:
            if cell.data_type == "f":  # never let typed text run as a formula
                cell.data_type = "s"
    for column in sheet.columns:
        width = max(len(str(c.value or "")) for c in column)
        sheet.column_dimensions[column[0].column_letter].width = min(width + 3, 50)
    buffer = BytesIO()
    book.save(buffer)
    return _download(buffer, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                     f"{filename}.xlsx")


def pdf(title, subtitle, headers, rows, filename):
    # The built-in PDF fonts cover Latin text only. Register a TTF font here for Ethiopic text.
    buffer = BytesIO()
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(buffer, pagesize=landscape(A4), title=title)
    table = Table([headers] + [[str(v) for v in row] for row in rows], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3b2a20")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
    ]))
    from xml.sax.saxutils import escape

    doc.build([Paragraph(escape(title), styles["Title"]), Paragraph(escape(subtitle), styles["Normal"]),
               Spacer(1, 12), table])
    return _download(buffer, "application/pdf", f"{filename}.pdf")
