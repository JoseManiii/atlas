import { InventoryDetailPage } from "@/features/inventory/inventory-detail-page";

export default function InventoryDetailRoute({
  params,
}: {
  params: { inventoryId: string };
}) {
  return <InventoryDetailPage inventoryId={params.inventoryId} />;
}
