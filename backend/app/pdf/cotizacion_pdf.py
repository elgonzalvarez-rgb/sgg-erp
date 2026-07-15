from __future__ import annotations

from datetime import timedelta
from io import BytesIO
from pathlib import Path

import qrcode
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


PRIMARY = colors.HexColor("#213547")
ACCENT = colors.HexColor("#1976D2")
LIGHT = colors.HexColor("#F2F5F8")
BORDER = colors.HexColor("#CBD5E1")
TEXT = colors.HexColor("#1F2937")
MUTED = colors.HexColor("#64748B")


def _money(value) -> str:
    amount = round(float(value or 0))
    return f"$ {amount:,.0f}".replace(",", ".")


def _safe(value, fallback="-") -> str:
    text = str(value or "").strip()
    return text or fallback


def _logo_path() -> Path | None:
    assets = Path(__file__).resolve().parents[1] / "assets"
    for name in ("logo.png", "logo.png.png"):
        candidate = assets / name
        if candidate.exists():
            return candidate
    return None


def _qr_image(quote):
    value = (
        "https://www.mantenimientosgg.cl/cotizaciones/"
        f"{quote.numero}?version={quote.version}"
    )
    qr = qrcode.QRCode(version=2, box_size=6, border=1)
    qr.add_data(value)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return Image(buffer, width=27 * mm, height=27 * mm)


def _styles():
    sample = getSampleStyleSheet()

    return {
        "title": ParagraphStyle(
            "QuoteTitle",
            parent=sample["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=18,
            leading=22,
            textColor=PRIMARY,
            alignment=TA_RIGHT,
        ),
        "subtitle": ParagraphStyle(
            "QuoteSubtitle",
            parent=sample["BodyText"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11,
            textColor=MUTED,
            alignment=TA_RIGHT,
        ),
        "section": ParagraphStyle(
            "QuoteSection",
            parent=sample["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=13,
            textColor=PRIMARY,
            spaceAfter=5,
        ),
        "body": ParagraphStyle(
            "QuoteBody",
            parent=sample["BodyText"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11,
            textColor=TEXT,
            alignment=TA_LEFT,
        ),
        "small": ParagraphStyle(
            "QuoteSmall",
            parent=sample["BodyText"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9,
            textColor=MUTED,
        ),
        "total": ParagraphStyle(
            "QuoteTotal",
            parent=sample["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=13,
            leading=16,
            textColor=PRIMARY,
            alignment=TA_RIGHT,
        ),
        "center": ParagraphStyle(
            "QuoteCenter",
            parent=sample["BodyText"],
            fontName="Helvetica",
            fontSize=7.5,
            leading=9,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
    }


def _header_table(quote, styles):
    logo_path = _logo_path()
    logo = (
        Image(str(logo_path), width=37 * mm, height=18 * mm, kind="proportional")
        if logo_path
        else Paragraph("<b>SGG ERP</b>", styles["section"])
    )

    created = quote.created_at.strftime("%d-%m-%Y")
    valid_until = (quote.created_at + timedelta(days=15)).strftime("%d-%m-%Y")

    right = Paragraph(
        (
            f"<b>COTIZACIÓN {quote.numero}</b><br/>"
            f"Versión {quote.version} · Estado: {quote.estado}<br/>"
            f"Emisión: {created}<br/>"
            f"Válida hasta: {valid_until}"
        ),
        styles["subtitle"],
    )

    table = Table([[logo, right]], colWidths=[85 * mm, 85 * mm])
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LINEBELOW", (0, 0), (-1, -1), 1.2, ACCENT),
            ]
        )
    )
    return table


def _info_table(quote, styles):
    order = quote.orden
    client = order.cliente
    vehicle = order.vehiculo

    client_text = (
        f"<b>Cliente:</b> {_safe(client.nombre)}<br/>"
        f"<b>RUT:</b> {_safe(client.rut)}<br/>"
        f"<b>Contacto:</b> {_safe(client.contacto or client.telefono)}<br/>"
        f"<b>Email:</b> {_safe(client.email)}<br/>"
        f"<b>Dirección:</b> {_safe(client.direccion)}"
    )

    vehicle_text = (
        f"<b>Vehículo:</b> {_safe(vehicle.marca)} {_safe(vehicle.modelo)}<br/>"
        f"<b>Patente:</b> {_safe(vehicle.patente)}<br/>"
        f"<b>Año:</b> {_safe(vehicle.anio)}<br/>"
        f"<b>VIN:</b> {_safe(vehicle.vin)}<br/>"
        f"<b>Kilometraje:</b> {_safe(order.kilometraje)} km"
    )

    table = Table(
        [
            [
                Paragraph(client_text, styles["body"]),
                Paragraph(vehicle_text, styles["body"]),
            ]
        ],
        colWidths=[85 * mm, 85 * mm],
    )
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def _items_table(quote, styles):
    data = [
        [
            Paragraph("<b>Tipo</b>", styles["small"]),
            Paragraph("<b>Descripción</b>", styles["small"]),
            Paragraph("<b>Cant.</b>", styles["small"]),
            Paragraph("<b>Precio</b>", styles["small"]),
            Paragraph("<b>Desc.</b>", styles["small"]),
            Paragraph("<b>Total</b>", styles["small"]),
        ]
    ]

    for item in quote.items:
        data.append(
            [
                Paragraph(_safe(item.tipo).replace("_", " ").title(), styles["small"]),
                Paragraph(_safe(item.descripcion), styles["small"]),
                Paragraph(f"{float(item.cantidad or 0):g}", styles["small"]),
                Paragraph(_money(item.precio_unitario), styles["small"]),
                Paragraph(_money(item.descuento), styles["small"]),
                Paragraph(_money(item.total), styles["small"]),
            ]
        )

    table = Table(
        data,
        repeatRows=1,
        colWidths=[25 * mm, 67 * mm, 13 * mm, 23 * mm, 20 * mm, 24 * mm],
    )
    commands = [
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]

    for row in range(1, len(data)):
        if row % 2 == 0:
            commands.append(("BACKGROUND", (0, row), (-1, row), LIGHT))

    table.setStyle(TableStyle(commands))
    return table


def _totals_table(quote, styles):
    data = [
        ["Subtotal", _money(quote.subtotal)],
        ["Descuento", f"- {_money(quote.descuento)}"],
        ["IVA 19%", _money(quote.iva)],
        ["TOTAL", _money(quote.total)],
    ]

    table = Table(data, colWidths=[45 * mm, 35 * mm], hAlign="RIGHT")
    table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, 2), "Helvetica"),
                ("FONTNAME", (0, 3), (-1, 3), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 2), 8.5),
                ("FONTSIZE", (0, 3), (-1, 3), 11),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("LINEABOVE", (0, 3), (-1, 3), 1, PRIMARY),
                ("BACKGROUND", (0, 3), (-1, 3), LIGHT),
                ("TEXTCOLOR", (0, 3), (-1, 3), PRIMARY),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return table


def _footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.line(18 * mm, 15 * mm, 192 * mm, 15 * mm)
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(
        18 * mm,
        10 * mm,
        "Mantenimientos GG · Confianza que mueve tu negocio",
    )
    canvas.drawRightString(
        192 * mm,
        10 * mm,
        f"Página {doc.page}",
    )
    canvas.restoreState()


def generar_pdf_cotizacion(quote) -> bytes:
    styles = _styles()
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=22 * mm,
        title=f"Cotización {quote.numero}",
        author="SGG ERP",
    )

    order = quote.orden
    story = [
        _header_table(quote, styles),
        Spacer(1, 8 * mm),
        _info_table(quote, styles),
        Spacer(1, 7 * mm),
        Paragraph("Diagnóstico técnico", styles["section"]),
        Table(
            [[Paragraph(_safe(order.diagnostico), styles["body"])]],
            colWidths=[170 * mm],
            style=TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            ),
        ),
        Spacer(1, 7 * mm),
        Paragraph("Detalle de la cotización", styles["section"]),
        _items_table(quote, styles),
        Spacer(1, 6 * mm),
        _totals_table(quote, styles),
        Spacer(1, 7 * mm),
        Paragraph("Observaciones y condiciones comerciales", styles["section"]),
        Table(
            [
                [
                    Paragraph(
                        (
                            f"{_safe(quote.observaciones, 'Sin observaciones adicionales.')}<br/><br/>"
                            "Vigencia: 15 días corridos desde la fecha de emisión.<br/>"
                            "Los trabajos adicionales no contemplados se cotizarán por separado.<br/>"
                            "La ejecución queda sujeta a aprobación de esta cotización."
                        ),
                        styles["body"],
                    )
                ]
            ],
            colWidths=[170 * mm],
            style=TableStyle(
                [
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            ),
        ),
        Spacer(1, 7 * mm),
        Table(
            [
                [
                    _qr_image(quote),
                    Paragraph(
                        (
                            "<b>Validación digital</b><br/>"
                            f"Código: {quote.numero}-V{quote.version}<br/>"
                            "www.mantenimientosgg.cl<br/><br/>"
                            "Servicio y Mantenimiento SGG<br/>"
                            "+56 9 4917 1835"
                        ),
                        styles["small"],
                    ),
                ]
            ],
            colWidths=[34 * mm, 136 * mm],
            style=TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                    ("LEFTPADDING", (0, 0), (-1, -1), 7),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]
            ),
        ),
    ]

    document.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()
