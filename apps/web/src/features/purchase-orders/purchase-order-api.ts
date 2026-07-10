import {
  apiUrl,
  atlasApi,
  atlasFetch,
  buildListQuery,
  defaultCompanyId,
  defaultUserId,
} from "@/lib/api-client";
import type { Product } from "@/features/products/product-api";
import type { Vendor } from "@/features/vendors/vendor-api";

export const purchaseOrderStatusOptions = [
  "open",
  "partially_received",
  "received",
  "cancelled",
] as const;

export type PurchaseOrderStatus = (typeof purchaseOrderStatusOptions)[number];

export type PurchaseOrderLine = {
  id: string;
  line_number: number;
  product_id: string;
  product_name: string;
  sku: string;
  quantity_ordered: string;
  quantity_received: string;
  unit_cost: string;
  line_total: string;
};

export type PurchaseOrderReceiptLine = {
  id: string;
  product_id: string;
  product_name: string;
  sku: string;
  quantity_received: string;
  received_unit_cost: string;
  line_total: string;
};

export type PurchaseOrderReceipt = {
  id: string;
  vendor_invoice_number: string;
  received_date: string;
  received_by_user_id: string | null;
  lines: PurchaseOrderReceiptLine[];
};

export type PurchaseOrder = {
  id: string;
  company_id: string;
  po_number: number;
  po_id: string;
  vendor_id: string;
  vendor_name: string;
  order_date: string;
  status: PurchaseOrderStatus;
  notes: string | null;
  lines: PurchaseOrderLine[];
  receiving_history: PurchaseOrderReceipt[];
  total: string;
  quantity_ordered: string;
  quantity_received: string;
  received_progress: string;
  fulfillment_percent: number;
  created_at: string;
  updated_at: string;
};

export type PurchaseOrderFormLine = {
  product_id: string;
  quantity_ordered: string;
  sku_query?: string;
  unit_cost: string;
};

export type PurchaseOrderFormValues = {
  vendor_id: string;
  order_date: string;
  notes: string;
  lines: PurchaseOrderFormLine[];
};

export type PurchaseOrderFormErrors = Partial<Record<string, string>>;

export type PurchaseOrderListParams = {
  date_from?: string;
  date_to?: string;
  search?: string;
  status?: string;
};

export function emptyPurchaseOrderFormValues(): PurchaseOrderFormValues {
  return {
    vendor_id: "",
    order_date: new Date().toISOString().slice(0, 10),
    notes: "",
    lines: [{ product_id: "", quantity_ordered: "", sku_query: "", unit_cost: "" }],
  };
}

export function formValuesFromPurchaseOrder(order: PurchaseOrder): PurchaseOrderFormValues {
  return {
    vendor_id: order.vendor_id,
    order_date: order.order_date,
    notes: order.notes ?? "",
    lines: order.lines.map((line) => ({
      product_id: line.product_id,
      quantity_ordered: line.quantity_ordered,
      sku_query: line.sku,
      unit_cost: line.unit_cost,
    })),
  };
}

export function validatePurchaseOrderForm(values: PurchaseOrderFormValues): PurchaseOrderFormErrors {
  const errors: PurchaseOrderFormErrors = {};
  if (!values.vendor_id) {
    errors.vendor_id = "Vendor is required.";
  }
  if (!values.order_date) {
    errors.order_date = "Order Date is required.";
  }
  values.lines.forEach((line, index) => {
    if (!line.product_id) {
      errors[`lines.${index}.product_id`] = line.sku_query?.trim()
        ? "Select a valid product."
        : "Product is required.";
    }
    if (!line.quantity_ordered || Number(line.quantity_ordered) <= 0) {
      errors[`lines.${index}.quantity_ordered`] = "Quantity Ordered is required.";
    }
    if (line.unit_cost === "" || Number(line.unit_cost) < 0) {
      errors[`lines.${index}.unit_cost`] = "Unit Cost is required.";
    }
  });
  return errors;
}

export function purchaseOrderPayload(values: PurchaseOrderFormValues) {
  return {
    vendor_id: values.vendor_id,
    order_date: values.order_date,
    notes: nullable(values.notes),
    lines: values.lines.map((line) => ({
      product_id: line.product_id,
      quantity_ordered: Number(line.quantity_ordered),
      unit_cost: Number(line.unit_cost),
    })),
  };
}

export const purchaseOrderApi = {
  cancel: (id: string) => atlasFetch<PurchaseOrder>(`/api/purchase-orders/${id}/cancel`, { method: "POST" }),
  close: (id: string) =>
    atlasFetch<PurchaseOrder>(`/api/purchase-orders/${id}/close`, {
      body: JSON.stringify({ confirm: true }),
      method: "POST",
    }),
  create: (values: PurchaseOrderFormValues) =>
    atlasApi.create<PurchaseOrder, object>("purchase-orders", purchaseOrderPayload(values)),
  detail: (id: string) => atlasApi.detail<PurchaseOrder>("purchase-orders", id),
  update: (id: string, values: PurchaseOrderFormValues) =>
    atlasApi.patch<PurchaseOrder, object>("purchase-orders", id, purchaseOrderPayload(values)),
  list: (params: PurchaseOrderListParams = {}) => {
    const query = buildListQuery({ ...params, page: 1, page_size: 100 });
    return atlasFetch<{ items: PurchaseOrder[]; page: number; page_size: number; total: number }>(
      `/api/purchase-orders${query ? `?${query}` : ""}`,
    );
  },
  downloadPdf: async (id: string, poNumber: string) => {
    const response = await fetch(`${apiUrl}/api/purchase-orders/${id}/pdf`, {
      headers: {
        "X-Company-Id": defaultCompanyId,
        "X-User-Id": defaultUserId,
      },
    });
    if (!response.ok) {
      const errorBody = await response.json().catch(() => null);
      throw new Error(errorBody?.detail ?? "Unable to download Purchase Order PDF.");
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${poNumber}.pdf`;
    link.click();
    window.URL.revokeObjectURL(url);
  },
  receive: (
    id: string,
    vendorInvoiceNumber: string,
    lines: Array<{ line_id: string; quantity_received: number; received_unit_cost: number }>,
  ) =>
    atlasFetch<PurchaseOrder>(`/api/purchase-orders/${id}/receive`, {
      body: JSON.stringify({ lines, vendor_invoice_number: vendorInvoiceNumber }),
      method: "POST",
    }),
};

export async function listActiveVendors() {
  const response = await atlasFetch<{ items: Vendor[] }>("/api/vendors?status=active&page_size=100");
  return response.items;
}

export async function listActiveProducts() {
  const response = await atlasFetch<{ items: Product[] }>("/api/products?status=active&page_size=100");
  return response.items;
}

export function formatPurchaseOrderStatus(status: PurchaseOrderStatus) {
  if (status === "open") return "Open";
  if (status === "partially_received") return "Partially Received";
  if (status === "received") return "Received";
  return "Cancelled";
}

export function formatMoney(value: string | number | null) {
  if (value === null || value === "") return "Not set";
  const amount = Number(value);
  if (Number.isNaN(amount)) return "Not set";
  return new Intl.NumberFormat("en-US", { currency: "USD", style: "currency" }).format(amount);
}

export function remainingQuantity(line: PurchaseOrderLine) {
  return Math.max(0, Number(line.quantity_ordered) - Number(line.quantity_received));
}

function nullable(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}
