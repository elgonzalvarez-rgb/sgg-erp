from __future__ import annotations

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    ParagraphStyle,
    getSampleStyleSheet,
)
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


BRAND = colors.HexColor("#17365D")
LIGHT = colors.HexColor("#D9EAF7")
BORDER = colors.HexColor("#A6A6A6")


def _safe(value, fallback="—") -> str:
    if value is None:
        return fallback

    text = str(value).strip()
    return text or fallback


def _money(value) -> str:
    number = float(value or 0)

    return "$" + f"{number:,.0f}".replace(
        ",",
        ".",
    )


def _date(value) -> str:
    if value is None:
        return "—"

    return value.strftime("%d-%m-%Y %H:%M")


def _styles():
    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="SGGTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=17,
            leading=20,
            textColor=BRAND,
            alignment=TA_CENTER,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SGGSubtitle",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=13,
            textColor=BRAND,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SGGSmall",
            parent=styles["Normal"],
            fontSize=8.5,
            leading=11,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SGGRight",
            parent=styles["Normal"],
            fontSize=9,
            leading=12,
            alignment=TA_RIGHT,
        )
    )

    return styles


def _doc(buffer: BytesIO):
    return SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=14 * mm,
        leftMargin=14 * mm,
        topMargin=14 * mm,
        bottomMargin=14 * mm,
        title="SGG ERP - Documento de Compra",
        author="SGG ERP",
    )


def _header(
    story,
    styles,
    title: str,
    number: str,
    status: str,
) -> None:
    story.append(
        Paragraph(
            "SGG ERP",
            styles["SGGTitle"],
        )
    )
    story.append(Spacer(1, 3 * mm))

    story.append(
        Table(
            [
                [
                    Paragraph(
                        title,
                        styles["SGGSubtitle"],
                    ),
                    Paragraph(
                        f"<b>{_safe(number)}</b>",
                        styles["SGGRight"],
                    ),
                ],
                [
                    Paragraph(
                        (
                            "Gestión Integral para Talleres "
                            "Mecánicos y Flotas"
                        ),
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        (
                            "Estado: "
                            f"<b>{_safe(status)}</b>"
                        ),
                        styles["SGGRight"],
                    ),
                ],
            ],
            colWidths=[110 * mm, 58 * mm],
            style=TableStyle(
                [
                    (
                        "BOX",
                        (0, 0),
                        (-1, -1),
                        0.6,
                        BORDER,
                    ),
                    (
                        "BACKGROUND",
                        (0, 0),
                        (-1, 0),
                        LIGHT,
                    ),
                    (
                        "VALIGN",
                        (0, 0),
                        (-1, -1),
                        "MIDDLE",
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        7,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        7,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                ]
            ),
        )
    )

    story.append(Spacer(1, 7 * mm))


def _info_table(rows):
    return Table(
        rows,
        colWidths=[
            30 * mm,
            54 * mm,
            34 * mm,
            50 * mm,
        ],
        style=TableStyle(
            [
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    BORDER,
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    LIGHT,
                ),
                (
                    "BACKGROUND",
                    (2, 0),
                    (2, -1),
                    LIGHT,
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
            ]
        ),
    )


def _items_table(rows, widths):
    return Table(
        rows,
        repeatRows=1,
        colWidths=widths,
        style=TableStyle(
            [
                (
                    "BACKGROUND",
                    (0, 0),
                    (-1, 0),
                    BRAND,
                ),
                (
                    "TEXTCOLOR",
                    (0, 0),
                    (-1, 0),
                    colors.white,
                ),
                (
                    "FONTNAME",
                    (0, 0),
                    (-1, 0),
                    "Helvetica-Bold",
                ),
                (
                    "FONTSIZE",
                    (0, 0),
                    (-1, -1),
                    8,
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.4,
                    BORDER,
                ),
                (
                    "ALIGN",
                    (2, 1),
                    (-1, -1),
                    "RIGHT",
                ),
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [
                        colors.white,
                        colors.HexColor("#F5F8FB"),
                    ],
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    4,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    4,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
            ]
        ),
    )


def build_purchase_order_pdf(order) -> bytes:
    buffer = BytesIO()
    styles = _styles()
    story = []

    _header(
        story,
        styles,
        "ORDEN DE COMPRA",
        order.numero,
        order.estado,
    )

    supplier = order.proveedor

    story.append(
        _info_table(
            [
                [
                    Paragraph(
                        "<b>Proveedor</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _safe(
                            supplier.razon_social
                        ),
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        "<b>RUT</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _safe(supplier.rut),
                        styles["SGGSmall"],
                    ),
                ],
                [
                    Paragraph(
                        "<b>Emisión</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _date(order.fecha_emision),
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        "<b>Entrega estimada</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _date(
                            order.fecha_entrega_estimada
                        ),
                        styles["SGGSmall"],
                    ),
                ],
                [
                    Paragraph(
                        "<b>Contacto</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _safe(supplier.contacto),
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        "<b>Condición de pago</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _safe(
                            supplier.condicion_pago
                        ),
                        styles["SGGSmall"],
                    ),
                ],
            ]
        )
    )

    story.append(Spacer(1, 6 * mm))

    rows = [
        [
            "Código",
            "Descripción",
            "Cantidad",
            "Precio unit.",
            "Descuento",
            "Total",
        ]
    ]

    for item in order.items:
        rows.append(
            [
                _safe(item.repuesto.codigo),
                _safe(item.descripcion),
                f"{float(item.cantidad or 0):g}",
                _money(item.precio_unitario),
                _money(item.descuento),
                _money(item.total),
            ]
        )

    story.append(
        _items_table(
            rows,
            [
                25 * mm,
                57 * mm,
                20 * mm,
                25 * mm,
                21 * mm,
                25 * mm,
            ],
        )
    )

    story.append(Spacer(1, 5 * mm))

    story.append(
        Table(
            [
                [
                    "Subtotal",
                    _money(order.subtotal),
                ],
                [
                    "Descuento",
                    _money(order.descuento),
                ],
                [
                    "IVA 19%",
                    _money(order.iva),
                ],
                [
                    "TOTAL",
                    _money(order.total),
                ],
            ],
            colWidths=[35 * mm, 35 * mm],
            hAlign="RIGHT",
            style=TableStyle(
                [
                    (
                        "GRID",
                        (0, 0),
                        (-1, -1),
                        0.4,
                        BORDER,
                    ),
                    (
                        "ALIGN",
                        (1, 0),
                        (1, -1),
                        "RIGHT",
                    ),
                    (
                        "FONTNAME",
                        (0, -1),
                        (-1, -1),
                        "Helvetica-Bold",
                    ),
                    (
                        "BACKGROUND",
                        (0, -1),
                        (-1, -1),
                        LIGHT,
                    ),
                    (
                        "FONTSIZE",
                        (0, 0),
                        (-1, -1),
                        9,
                    ),
                    (
                        "LEFTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "RIGHTPADDING",
                        (0, 0),
                        (-1, -1),
                        6,
                    ),
                    (
                        "TOPPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                    (
                        "BOTTOMPADDING",
                        (0, 0),
                        (-1, -1),
                        5,
                    ),
                ]
            ),
        )
    )

    if order.observaciones:
        story.append(Spacer(1, 6 * mm))
        story.append(
            Paragraph(
                "<b>Observaciones</b>",
                styles["SGGSubtitle"],
            )
        )
        story.append(
            Paragraph(
                _safe(order.observaciones),
                styles["SGGSmall"],
            )
        )

    story.append(Spacer(1, 16 * mm))
    story.append(
        Table(
            [
                [
                    "____________________________",
                    "____________________________",
                ],
                [
                    "Autorizado por",
                    "Recepción proveedor",
                ],
            ],
            colWidths=[80 * mm, 80 * mm],
            style=TableStyle(
                [
                    (
                        "ALIGN",
                        (0, 0),
                        (-1, -1),
                        "CENTER",
                    ),
                    (
                        "FONTSIZE",
                        (0, 0),
                        (-1, -1),
                        8,
                    ),
                ]
            ),
        )
    )

    _doc(buffer).build(story)
    return buffer.getvalue()


def build_purchase_receipt_pdf(
    receipt,
    order,
) -> bytes:
    buffer = BytesIO()
    styles = _styles()
    story = []

    _header(
        story,
        styles,
        "RECEPCIÓN DE COMPRA",
        receipt.numero,
        order.estado,
    )

    story.append(
        _info_table(
            [
                [
                    Paragraph(
                        "<b>Orden de compra</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _safe(order.numero),
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        "<b>Fecha</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _date(
                            receipt.fecha_recepcion
                        ),
                        styles["SGGSmall"],
                    ),
                ],
                [
                    Paragraph(
                        "<b>Proveedor</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _safe(
                            order.proveedor
                            .razon_social
                        ),
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        "<b>Documento</b>",
                        styles["SGGSmall"],
                    ),
                    Paragraph(
                        _safe(
                            receipt
                            .documento_referencia
                        ),
                        styles["SGGSmall"],
                    ),
                ],
            ]
        )
    )

    story.append(Spacer(1, 6 * mm))

    rows = [
        [
            "Código",
            "Repuesto",
            "Cantidad",
            "Costo unit.",
            "Stock anterior",
            "Stock nuevo",
        ]
    ]

    for item in receipt.items:
        rows.append(
            [
                _safe(item.repuesto.codigo),
                _safe(item.repuesto.nombre),
                f"{float(item.cantidad or 0):g}",
                _money(item.costo_unitario),
                f"{float(item.stock_anterior or 0):g}",
                f"{float(item.stock_nuevo or 0):g}",
            ]
        )

    story.append(
        _items_table(
            rows,
            [
                25 * mm,
                55 * mm,
                20 * mm,
                27 * mm,
                23 * mm,
                23 * mm,
            ],
        )
    )

    if receipt.observaciones:
        story.append(Spacer(1, 6 * mm))
        story.append(
            Paragraph(
                "<b>Observaciones</b>",
                styles["SGGSubtitle"],
            )
        )
        story.append(
            Paragraph(
                _safe(receipt.observaciones),
                styles["SGGSmall"],
            )
        )

    story.append(Spacer(1, 18 * mm))
    story.append(
        Table(
            [
                [
                    "____________________________",
                    "____________________________",
                ],
                [
                    "Recibido por",
                    "Entrega proveedor",
                ],
            ],
            colWidths=[80 * mm, 80 * mm],
            style=TableStyle(
                [
                    (
                        "ALIGN",
                        (0, 0),
                        (-1, -1),
                        "CENTER",
                    ),
                    (
                        "FONTSIZE",
                        (0, 0),
                        (-1, -1),
                        8,
                    ),
                ]
            ),
        )
    )

    _doc(buffer).build(story)
    return buffer.getvalue()
