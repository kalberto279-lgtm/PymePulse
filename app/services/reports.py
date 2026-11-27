"""Generación automática de reportes PDF (ReportLab)."""
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app import config
from app.services import analytics, inventory

BLUE, LIGHT = colors.HexColor("#1F3A8A"), colors.HexColor("#EEF2FF")


def _table(data, widths=None):
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CBD5E1")), ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def generate_pdf_report(conn, path, start, end, business: str | None = None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    cur = config.CURRENCY
    k = analytics.kpis(conn, start, end)
    top = analytics.top_products(conn, start, end, limit=8)
    low = inventory.low_stock(conn)

    ss = getSampleStyleSheet()
    title = ParagraphStyle("t", parent=ss["Title"], textColor=BLUE, alignment=0, fontSize=22)
    h2 = ParagraphStyle("h", parent=ss["Heading2"], textColor=BLUE, spaceBefore=14)
    story = [
        Paragraph("Reporte de ventas e inventario", title),
        Paragraph(f"{business or config.BUSINESS_NAME} · {start} a {end} · generado {datetime.now():%d/%m/%Y %H:%M}", ss["Normal"]),
        Spacer(1, 14), Paragraph("Indicadores clave", h2),
        _table([["Indicador", "Valor"],
                ["Ingresos", f"{cur}{k['revenue']:,.2f}"], ["Utilidad bruta", f"{cur}{k['profit']:,.2f}"],
                ["Margen", f"{k['margin_pct']:.1f} %"], ["Tickets", f"{k['tickets']:,}"],
                ["Ticket promedio", f"{cur}{k['avg_ticket']:,.2f}"], ["Unidades vendidas", f"{int(k['units']):,}"]],
               [8 * cm, 5 * cm]),
        Paragraph("Productos más vendidos", h2),
    ]
    rows = [["Producto", "Unidades", "Ingresos", "Utilidad"]] + [
        [r["product"], f"{int(r['units']):,}", f"{cur}{r['revenue']:,.2f}", f"{cur}{r['profit']:,.2f}"] for _, r in top.iterrows()
    ]
    story.append(_table(rows, [7 * cm, 2.5 * cm, 3.5 * cm, 3.5 * cm]) if len(rows) > 1 else Paragraph("Sin ventas en el periodo.", ss["Normal"]))
    story.append(Paragraph("Alertas de stock bajo", h2))
    rows = [["Producto", "Stock", "Mínimo"]] + [[r["name"], str(r["stock"]), str(r["min_stock"])] for _, r in low.iterrows()]
    story.append(_table(rows, [9 * cm, 3 * cm, 3 * cm]) if len(rows) > 1 else Paragraph("Sin alertas de stock.", ss["Normal"]))
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm,
                      title="Reporte PymePulse", author="PymePulse").build(story)
    return path
