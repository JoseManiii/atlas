from decimal import Decimal
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.company_profile import CompanyProfile
from app.models.purchase_order import PurchaseOrder

PAGE_WIDTH, PAGE_HEIGHT = LETTER
LEFT_MARGIN = 0.55 * inch
RIGHT_MARGIN = 0.55 * inch
TOP_MARGIN = 0.52 * inch
BOTTOM_MARGIN = 0.65 * inch
CONTENT_WIDTH = PAGE_WIDTH - LEFT_MARGIN - RIGHT_MARGIN
MUTED = colors.HexColor("#6b7280")
INK = colors.HexColor("#111827")
LINE = colors.HexColor("#d1d5db")
SOFT_LINE = colors.HexColor("#e5e7eb")
HEADER_FILL = colors.HexColor("#f9fafb")


def build_purchase_order_pdf(order: PurchaseOrder, company_profile: CompanyProfile) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        rightMargin=RIGHT_MARGIN,
        leftMargin=LEFT_MARGIN,
        topMargin=TOP_MARGIN,
        bottomMargin=BOTTOM_MARGIN,
    )
    styles = pdf_styles()
    story = [
        header_table(order, company_profile, styles),
        Spacer(1, 0.34 * inch),
        party_table(order, company_profile, styles),
        Spacer(1, 0.28 * inch),
        product_table(order, styles),
        Spacer(1, 0.26 * inch),
        notes_and_total(order, styles),
    ]

    document.build(
        story,
        canvasmaker=lambda *args, **kwargs: NumberedCanvas(*args, order=order, **kwargs),
    )
    return buffer.getvalue()


def header_table(
    order: PurchaseOrder,
    company_profile: CompanyProfile,
    styles: dict[str, ParagraphStyle],
) -> Table:
    details = [
        [label("PO Number", styles), value(order.po_id, styles)],
        [label("Order Date", styles), value(order.order_date.isoformat(), styles)],
        [label("Payment Terms", styles), value(order.vendor.payment_terms or "Not set", styles)],
        [label("Status", styles), value(format_status(order.status), styles)],
    ]
    details_table = Table(details, colWidths=[1.18 * inch, 1.65 * inch], hAlign="RIGHT")
    details_table.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    title_block = [
        paragraph("PURCHASE ORDER", styles["document_title"]),
        Spacer(1, 0.08 * inch),
        details_table,
    ]
    table = Table(
        [[paragraph(company_profile.company_name, styles["company_name"]), title_block]],
        colWidths=[CONTENT_WIDTH * 0.52, CONTENT_WIDTH * 0.48],
    )
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return table


def party_table(
    order: PurchaseOrder,
    company_profile: CompanyProfile,
    styles: dict[str, ParagraphStyle],
) -> Table:
    bill_to_block = section_block(
        "BILL TO",
        company_profile_lines(company_profile, address_type="postal"),
        styles,
    )
    vendor_block = section_block("VENDOR", vendor_lines(order), styles)
    ship_to_block = section_block(
        "SHIP TO",
        company_profile_lines(company_profile, address_type="physical"),
        styles,
    )
    table = Table(
        [[bill_to_block, ship_to_block], [vendor_block, ""]],
        colWidths=[CONTENT_WIDTH * 0.49, CONTENT_WIDTH * 0.49],
        hAlign="LEFT",
    )
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 1), (-1, 1), 18),
            ]
        )
    )
    return table


def product_table(order: PurchaseOrder, styles: dict[str, ParagraphStyle]) -> Table:
    table_data = [
        [
            label("SKU", styles),
            label("Product Name", styles),
            label("Quantity Ordered", styles),
            label("Unit", styles),
            label("Unit Cost", styles),
            label("Line Total", styles),
        ]
    ]
    for line in order.lines:
        line_total = line.quantity_ordered * line.unit_cost
        table_data.append(
            [
                value(line.product.sku, styles),
                paragraph(line.product.name, styles["table_cell"]),
                value(format_decimal(line.quantity_ordered), styles),
                value(format_unit(line.product.unit_type), styles),
                value(money(line.unit_cost), styles),
                value(money(line_total), styles),
            ]
        )

    table = Table(
        table_data,
        colWidths=[
            0.85 * inch,
            2.45 * inch,
            1.05 * inch,
            0.7 * inch,
            1.0 * inch,
            1.1 * inch,
        ],
        repeatRows=1,
    )
    table.setStyle(
        TableStyle(
            [
                ("LINEABOVE", (0, 0), (-1, 0), 0.7, LINE),
                ("LINEBELOW", (0, 0), (-1, 0), 0.7, LINE),
                ("LINEBELOW", (0, 1), (-1, -1), 0.4, SOFT_LINE),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (2, 1), (2, -1), "RIGHT"),
                ("ALIGN", (4, 1), (-1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    return table


def notes_and_total(order: PurchaseOrder, styles: dict[str, ParagraphStyle]) -> Table:
    notes_content = ""
    if order.notes:
        notes_content = [
            paragraph("NOTES", styles["section_label"]),
            Spacer(1, 0.07 * inch),
            paragraph(order.notes, styles["body"]),
        ]
    total = sum((line.quantity_ordered * line.unit_cost for line in order.lines), Decimal("0"))
    total_table = Table(
        [
            [
                paragraph("Total Amount", styles["total_label"]),
                paragraph(money(total), styles["total_value"]),
            ]
        ],
        colWidths=[1.35 * inch, 1.45 * inch],
        hAlign="RIGHT",
    )
    total_table.setStyle(
        TableStyle(
            [
                ("BOX", (0, 0), (-1, -1), 0.8, INK),
                ("BACKGROUND", (0, 0), (-1, -1), HEADER_FILL),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    table = Table(
        [[notes_content, total_table]],
        colWidths=[CONTENT_WIDTH * 0.55, CONTENT_WIDTH * 0.45],
    )
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return table


def section_block(
    title: str,
    lines: list[str],
    styles: dict[str, ParagraphStyle],
) -> list:
    content = [paragraph(title, styles["section_label"]), Spacer(1, 0.09 * inch)]
    for index, line in enumerate(lines):
        content.append(paragraph(line, styles["party_name"] if index == 0 else styles["body"]))
        if index == 0:
            content.append(Spacer(1, 0.02 * inch))
    return content


def vendor_lines(order: PurchaseOrder) -> list[str]:
    lines = [order.vendor.name]
    optional_lines = [
        order.vendor.contact_name,
        order.vendor.phone,
        order.vendor.email,
        format_vendor_address(order),
        f"Tax ID: {order.vendor.tax_id}" if order.vendor.tax_id else None,
        f"Payment Terms: {order.vendor.payment_terms}" if order.vendor.payment_terms else None,
    ]
    lines.extend(line for line in optional_lines if line)
    return lines


def company_profile_lines(company_profile: CompanyProfile, *, address_type: str) -> list[str]:
    lines = [company_profile.company_name]
    optional_lines = [
        format_company_address(company_profile, address_type=address_type),
        company_profile.phone,
        company_profile.email,
        f"Tax ID: {company_profile.tax_id}" if company_profile.tax_id else None,
    ]
    lines.extend(line for line in optional_lines if line)
    return lines


def format_company_address(company_profile: CompanyProfile, *, address_type: str) -> str | None:
    if address_type == "postal":
        parts = [
            company_profile.postal_street_address,
            company_profile.postal_city,
            company_profile.postal_state,
            company_profile.postal_zip_code,
            company_profile.postal_country,
        ]
    else:
        parts = [
            company_profile.physical_street_address,
            company_profile.physical_city,
            company_profile.physical_state,
            company_profile.physical_zip_code,
            company_profile.physical_country,
        ]
    clean_parts = [part for part in parts if part]
    return ", ".join(clean_parts) if clean_parts else None


def format_vendor_address(order: PurchaseOrder) -> str | None:
    parts = [
        order.vendor.street,
        order.vendor.city,
        order.vendor.state,
        order.vendor.zip_code,
        order.vendor.country,
    ]
    clean_parts = [part for part in parts if part]
    return ", ".join(clean_parts) if clean_parts else None


def label(text: str, styles: dict[str, ParagraphStyle]) -> Paragraph:
    return paragraph(text, styles["field_label"])


def value(text: object, styles: dict[str, ParagraphStyle]) -> Paragraph:
    return paragraph(str(text), styles["body"])


def paragraph(text: object, style: ParagraphStyle) -> Paragraph:
    return Paragraph(escape(str(text)), style)


def pdf_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "company_name": ParagraphStyle(
            "AtlasCompanyName",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=21,
            leading=25,
            textColor=INK,
        ),
        "document_title": ParagraphStyle(
            "AtlasDocumentTitle",
            parent=base["Normal"],
            alignment=2,
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=INK,
        ),
        "section_label": ParagraphStyle(
            "AtlasSectionLabel",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9,
            textColor=INK,
        ),
        "party_name": ParagraphStyle(
            "AtlasPartyName",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=INK,
        ),
        "field_label": ParagraphStyle(
            "AtlasFieldLabel",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=INK,
        ),
        "body": ParagraphStyle(
            "AtlasBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=12,
            textColor=INK,
        ),
        "table_cell": ParagraphStyle(
            "AtlasTableCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.5,
            leading=11,
            textColor=INK,
        ),
        "total_label": ParagraphStyle(
            "AtlasTotalLabel",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=12,
            textColor=INK,
        ),
        "total_value": ParagraphStyle(
            "AtlasTotalValue",
            parent=base["Normal"],
            alignment=2,
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=12,
            textColor=INK,
        ),
    }


def money(value: Decimal) -> str:
    return f"${value:,.2f}"


def format_decimal(value: Decimal) -> str:
    normalized = value.normalize()
    if normalized == normalized.to_integral():
        return str(normalized.quantize(Decimal("1")))
    return str(normalized)


def format_status(status: str) -> str:
    return status.replace("_", " ").title()


def format_unit(unit_type: str) -> str:
    return unit_type.replace("_", " ").title()


class NumberedCanvas(Canvas):
    def __init__(self, *args, order: PurchaseOrder, **kwargs):
        super().__init__(*args, **kwargs)
        self.order = order
        self.saved_pages = []

    def showPage(self) -> None:
        self.saved_pages.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        page_count = len(self.saved_pages)
        for page_state in self.saved_pages:
            self.__dict__.update(page_state)
            self.draw_footer(page_count)
            super().showPage()
        super().save()

    def draw_footer(self, page_count: int) -> None:
        self.saveState()
        page_number = self._pageNumber
        self.setFont("Helvetica", 7)
        self.setFillColor(MUTED)
        y = 0.34 * inch
        self.drawString(LEFT_MARGIN, y, f"Purchase Order {self.order.po_id}")
        self.drawCentredString(PAGE_WIDTH / 2, y, f"Page {page_number} of {page_count}")
        self.restoreState()
