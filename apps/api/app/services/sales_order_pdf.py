from decimal import Decimal
from io import BytesIO
from uuid import UUID
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.company_profile import CompanyProfile
from app.models.customer import Customer
from app.models.sales_order import SalesOrder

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


def build_sales_order_pdf(
    order: SalesOrder,
    company_profile: CompanyProfile,
    inventory_by_product_id: dict[UUID, Decimal],
) -> bytes:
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
        Spacer(1, 0.26 * inch),
        customer_block(order, styles),
        Spacer(1, 0.18 * inch),
        order_info_table(order, styles),
        Spacer(1, 0.24 * inch),
        product_table(order, inventory_by_product_id, styles),
        Spacer(1, 0.22 * inch),
        total_and_picking_fields(order, styles),
    ]

    document.build(
        story,
        canvasmaker=lambda *args, **kwargs: NumberedCanvas(*args, order=order, **kwargs),
    )
    return buffer.getvalue()


def header_table(
    order: SalesOrder,
    company_profile: CompanyProfile,
    styles: dict[str, ParagraphStyle],
) -> Table:
    details = [[label("Order Date", styles), value(order.order_date.isoformat(), styles)]]
    details_table = Table(details, colWidths=[1.35 * inch, 1.25 * inch], hAlign="RIGHT")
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
        paragraph("Sales Order", styles["document_title"]),
        Spacer(1, 0.05 * inch),
        paragraph(order.sales_order_id, styles["document_number"]),
        Spacer(1, 0.11 * inch),
        details_table,
    ]
    company_lines_block = section_lines(company_profile_lines(company_profile), styles)
    table = Table(
        [[company_lines_block, title_block]],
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


def customer_block(order: SalesOrder, styles: dict[str, ParagraphStyle]) -> Table:
    table = Table(
        [[section_block("BILL TO / CUSTOMER", customer_lines(order.customer), styles)]],
        colWidths=[CONTENT_WIDTH],
    )
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return table


def order_info_table(order: SalesOrder, styles: dict[str, ParagraphStyle]) -> Table:
    rows = [
        [
            label("Customer PO Number", styles),
            label("Customer ID", styles),
            label("City / Pueblo", styles),
        ],
        [
            value(order.customer_po_number or "", styles),
            value(order.customer.customer_id or "", styles),
            value(order.customer.shipping_city or "", styles),
        ],
    ]
    table = Table(rows, colWidths=[CONTENT_WIDTH / 3, CONTENT_WIDTH / 3, CONTENT_WIDTH / 3])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), HEADER_FILL),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, SOFT_LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def product_table(
    order: SalesOrder,
    inventory_by_product_id: dict[UUID, Decimal],
    styles: dict[str, ParagraphStyle],
) -> Table:
    table_data = [
        [
            label("Qty", styles),
            label("Ship", styles),
            label("SKU", styles),
            label("Unit", styles),
            label("Product Name / Description", styles),
            label("Category", styles),
            label("Available", styles),
            label("Price", styles),
            label("Subtotal", styles),
        ]
    ]
    for line in order.lines:
        available = inventory_by_product_id.get(line.product_id, Decimal("0"))
        line_total = line.quantity_ordered * line.sales_price
        table_data.append(
            [
                value(format_decimal(line.quantity_ordered), styles),
                paragraph(" ", styles["table_cell"]),
                value(line.product.sku, styles),
                value(format_unit(line.product.unit_type), styles),
                paragraph(line.product.name, styles["table_cell"]),
                paragraph(line.product.category or "", styles["table_cell"]),
                value(format_decimal(available), styles),
                value(money(line.sales_price), styles),
                value(money(line_total), styles),
            ]
        )

    table = Table(
        table_data,
        colWidths=[
            0.43 * inch,
            0.5 * inch,
            0.72 * inch,
            0.55 * inch,
            1.72 * inch,
            0.76 * inch,
            0.72 * inch,
            0.78 * inch,
            0.92 * inch,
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
                ("ALIGN", (0, 1), (1, -1), "RIGHT"),
                ("ALIGN", (6, 1), (-1, -1), "RIGHT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return table


def total_and_picking_fields(order: SalesOrder, styles: dict[str, ParagraphStyle]) -> Table:
    picking_fields = Table(
        [[paragraph("Picked by:", styles["field_label"]), paragraph("", styles["body"])]],
        colWidths=[1.25 * inch, 3.15 * inch],
    )
    picking_fields.setStyle(
        TableStyle(
            [
                ("LINEBELOW", (1, 0), (1, -1), 0.6, LINE),
                ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    total = sum((line.quantity_ordered * line.sales_price for line in order.lines), Decimal("0"))
    total_table = Table(
        [
            [
                paragraph("Total", styles["total_label"]),
                paragraph(money(total), styles["total_value"]),
            ]
        ],
        colWidths=[1.0 * inch, 1.4 * inch],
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
        [[picking_fields, total_table]],
        colWidths=[CONTENT_WIDTH * 0.62, CONTENT_WIDTH * 0.38],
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
    content.extend(section_lines(lines, styles))
    return content


def section_lines(lines: list[str], styles: dict[str, ParagraphStyle]) -> list:
    content = []
    for index, line in enumerate(lines):
        content.append(paragraph(line, styles["party_name"] if index == 0 else styles["body"]))
        if index == 0:
            content.append(Spacer(1, 0.02 * inch))
    return content


def company_profile_lines(company_profile: CompanyProfile) -> list[str]:
    lines = [company_profile.company_name]
    address = format_company_address(company_profile)
    optional_lines = [
        address,
        company_profile.phone,
        company_profile.email,
        f"Tax ID: {company_profile.tax_id}" if company_profile.tax_id else None,
    ]
    lines.extend(line for line in optional_lines if line)
    return lines


def customer_lines(customer: Customer) -> list[str]:
    lines = [customer.name]
    billing_address = format_customer_address(customer, "billing")
    shipping_address = format_customer_address(customer, "shipping")
    optional_lines = [
        f"Customer ID: {customer.customer_id}" if customer.customer_id else None,
        customer.contact_name,
        customer.phone,
        customer.email,
        f"Billing: {billing_address}" if billing_address else None,
        f"Shipping: {shipping_address}" if shipping_address else None,
    ]
    lines.extend(line for line in optional_lines if line)
    return lines


def format_company_address(company_profile: CompanyProfile) -> str | None:
    physical_parts = [
        company_profile.physical_street_address,
        company_profile.physical_city,
        company_profile.physical_state,
        company_profile.physical_zip_code,
        company_profile.physical_country,
    ]
    postal_parts = [
        company_profile.postal_street_address,
        company_profile.postal_city,
        company_profile.postal_state,
        company_profile.postal_zip_code,
        company_profile.postal_country,
    ]
    clean_parts = [part for part in physical_parts if part] or [
        part for part in postal_parts if part
    ]
    return ", ".join(clean_parts) if clean_parts else None


def format_customer_address(customer: Customer, address_type: str) -> str | None:
    if address_type == "billing":
        parts = [
            customer.billing_street,
            customer.billing_city,
            customer.billing_state,
            customer.billing_zip_code,
            customer.billing_country,
        ]
    else:
        parts = [
            customer.shipping_street,
            customer.shipping_city,
            customer.shipping_state,
            customer.shipping_zip_code,
            customer.shipping_country,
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
            "AtlasSalesCompanyName",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=21,
            leading=25,
            textColor=INK,
        ),
        "document_title": ParagraphStyle(
            "AtlasSalesDocumentTitle",
            parent=base["Normal"],
            alignment=2,
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=INK,
        ),
        "document_number": ParagraphStyle(
            "AtlasSalesDocumentNumber",
            parent=base["Normal"],
            alignment=2,
            fontName="Helvetica-Bold",
            fontSize=26,
            leading=30,
            textColor=INK,
        ),
        "section_label": ParagraphStyle(
            "AtlasSalesSectionLabel",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.5,
            leading=9,
            textColor=INK,
        ),
        "party_name": ParagraphStyle(
            "AtlasSalesPartyName",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=15,
            textColor=INK,
        ),
        "field_label": ParagraphStyle(
            "AtlasSalesFieldLabel",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10,
            textColor=INK,
        ),
        "body": ParagraphStyle(
            "AtlasSalesBody",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=11.5,
            textColor=INK,
        ),
        "table_cell": ParagraphStyle(
            "AtlasSalesTableCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.0,
            leading=10.5,
            textColor=INK,
        ),
        "total_label": ParagraphStyle(
            "AtlasSalesTotalLabel",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=12,
            textColor=INK,
        ),
        "total_value": ParagraphStyle(
            "AtlasSalesTotalValue",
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


def format_unit(unit_type: str) -> str:
    return unit_type.replace("_", " ").title()


class NumberedCanvas(Canvas):
    def __init__(self, *args, order: SalesOrder, **kwargs):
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
        self.drawString(LEFT_MARGIN, y, f"Sales Order {self.order.sales_order_id}")
        self.drawCentredString(PAGE_WIDTH / 2, y, f"Page {page_number} of {page_count}")
        self.restoreState()
