from decimal import Decimal
from io import BytesIO
from uuid import UUID

from pypdf import PdfReader, PdfWriter

from app.models.company_profile import CompanyProfile
from app.models.shipping import ShippingRoute
from app.services.sales_order_pdf import build_sales_order_pdf


def build_route_pdf_package(
    route: ShippingRoute,
    company_profile: CompanyProfile,
    inventory_by_product_id: dict[UUID, Decimal],
) -> bytes:
    writer = PdfWriter()
    for assignment in sorted(route.assignments, key=lambda item: item.sequence):
        sales_order_pdf = build_sales_order_pdf(
            assignment.sales_order,
            company_profile,
            inventory_by_product_id,
        )
        reader = PdfReader(BytesIO(sales_order_pdf))
        for page in reader.pages:
            writer.add_page(page)

    output = BytesIO()
    writer.write(output)
    return output.getvalue()
