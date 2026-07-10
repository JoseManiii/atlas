import { atlasFetch } from "@/lib/api-client";

export type InventoryRecord = {
  id: string;
  product_id: string;
  product_name: string;
  sku: string;
  quantity_on_hand: string;
  average_unit_cost: string;
  inventory_value: string;
  last_received_date: string | null;
  last_purchase_order_id: string | null;
  last_purchase_order_number: string | null;
};

export type InventoryMovement = {
  id: string;
  occurred_at: string;
  movement_type: string;
  reference: string;
  vendor_invoice_number: string;
  quantity_change: string;
  received_unit_cost: string;
  average_unit_cost_after: string;
};

export type InventoryDetail = InventoryRecord & {
  movements: InventoryMovement[];
};

export type InventoryListResponse = {
  items: InventoryRecord[];
  page: number;
  page_size: number;
  total: number;
  total_products: number;
  total_units_on_hand: string;
  total_inventory_value: string;
};

export const inventoryApi = {
  list: () =>
    atlasFetch<InventoryListResponse>("/api/inventory?page_size=100"),
  detail: (id: string) => atlasFetch<InventoryDetail>(`/api/inventory/${id}`),
};

export function formatInventoryMoney(value: string | number | null) {
  if (value === null || value === "") return "Not set";
  const amount = Number(value);
  if (Number.isNaN(amount)) return "Not set";
  return new Intl.NumberFormat("en-US", { currency: "USD", style: "currency" }).format(amount);
}

export function formatInventoryDate(value: string | null) {
  return value ? new Date(value).toLocaleDateString() : "Not set";
}

export function formatMovementType(value: string) {
  if (value === "po_receipt") return "PO Receipt";
  return value.replaceAll("_", " ");
}
