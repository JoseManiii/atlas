import { SalesOrderDetailPage } from "@/features/sales-orders/sales-order-detail-page";

export default function SalesOrderDetailRoute({ params }: { params: { salesOrderId: string } }) {
  return <SalesOrderDetailPage salesOrderId={params.salesOrderId} />;
}
