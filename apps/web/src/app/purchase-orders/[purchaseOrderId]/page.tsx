import { PurchaseOrderDetailPage } from "@/features/purchase-orders/purchase-order-detail-page";

export default function PurchaseOrderDetailRoute({
  params,
}: {
  params: { purchaseOrderId: string };
}) {
  return <PurchaseOrderDetailPage purchaseOrderId={params.purchaseOrderId} />;
}
