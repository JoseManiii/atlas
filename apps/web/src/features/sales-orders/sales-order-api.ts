import type { Customer } from "@/features/customers/customer-api";
import type { Product } from "@/features/products/product-api";
import {
  apiUrl,
  atlasApi,
  atlasFetch,
  buildListQuery,
  defaultCompanyId,
  defaultUserId,
} from "@/lib/api-client";

export const salesOrderStatusOptions = [
  "open",
  "assigned_to_route",
  "invoiced",
  "cancelled",
] as const;

export type SalesOrderStatus = (typeof salesOrderStatusOptions)[number];

export type SalesOrderLine = {
  average_unit_cost: string;
  id: string;
  line_cost: string;
  line_profit: string;
  line_number: number;
  line_total: string;
  product_id: string;
  product_name: string;
  quantity_ordered: string;
  sales_price: string;
  sku: string;
  unit_type: string;
};

export type SalesOrder = {
  company_id: string;
  created_at: string;
  customer_id: string;
  customer_name: string;
  customer_po_number: string | null;
  id: string;
  estimated_cost: string;
  lines: SalesOrderLine[];
  margin_percent: string;
  notes: string | null;
  order_date: string;
  profit: string;
  sales_order_id: string;
  sales_order_number: number;
  status: SalesOrderStatus;
  total: string;
  updated_at: string;
};

export type SalesOrderFormLine = {
  product_id: string;
  quantity_ordered: string;
  sales_price: string;
  sku_query?: string;
};

export type SalesOrderFormValues = {
  customer_id: string;
  customer_po_number: string;
  lines: SalesOrderFormLine[];
  notes: string;
  order_date: string;
};

export type SalesOrderFormErrors = Partial<Record<string, string>>;

export type SalesOrderListParams = {
  date_from?: string;
  date_to?: string;
  search?: string;
  status?: string;
};

export function emptySalesOrderFormValues(): SalesOrderFormValues {
  return {
    customer_id: "",
    customer_po_number: "",
    lines: [{ product_id: "", quantity_ordered: "", sales_price: "", sku_query: "" }],
    notes: "",
    order_date: new Date().toISOString().slice(0, 10),
  };
}

export function formValuesFromSalesOrder(order: SalesOrder): SalesOrderFormValues {
  return {
    customer_id: order.customer_id,
    customer_po_number: order.customer_po_number ?? "",
    lines: order.lines.map((line) => ({
      product_id: line.product_id,
      quantity_ordered: line.quantity_ordered,
      sales_price: line.sales_price,
      sku_query: line.sku,
    })),
    notes: order.notes ?? "",
    order_date: order.order_date,
  };
}

export function validateSalesOrderForm(values: SalesOrderFormValues): SalesOrderFormErrors {
  const errors: SalesOrderFormErrors = {};
  if (!values.customer_id) {
    errors.customer_id = "Customer is required.";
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
    if (line.sales_price === "" || Number(line.sales_price) < 0) {
      errors[`lines.${index}.sales_price`] = "Sales Price is required.";
    }
  });
  return errors;
}

export function salesOrderPayload(values: SalesOrderFormValues) {
  return {
    customer_id: values.customer_id,
    customer_po_number: nullable(values.customer_po_number),
    lines: values.lines.map((line) => ({
      product_id: line.product_id,
      quantity_ordered: Number(line.quantity_ordered),
      sales_price: Number(line.sales_price),
    })),
    notes: nullable(values.notes),
    order_date: values.order_date,
  };
}

export const salesOrderApi = {
  cancel: (id: string) =>
    atlasFetch<SalesOrder>(`/api/sales-orders/${id}/cancel`, { method: "POST" }),
  create: (values: SalesOrderFormValues) =>
    atlasApi.create<SalesOrder, object>("sales-orders", salesOrderPayload(values)),
  detail: (id: string) => atlasApi.detail<SalesOrder>("sales-orders", id),
  downloadPdf: async (id: string, salesOrderNumber: string) => {
    const response = await fetch(`${apiUrl}/api/sales-orders/${id}/pdf`, {
      headers: {
        "X-Company-Id": defaultCompanyId,
        "X-User-Id": defaultUserId,
      },
    });
    if (!response.ok) {
      const errorBody = await response.json().catch(() => null);
      throw new Error(errorBody?.detail ?? "Unable to download Sales Order PDF.");
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${salesOrderNumber}.pdf`;
    link.click();
    window.URL.revokeObjectURL(url);
  },
  list: (params: SalesOrderListParams = {}) => {
    const query = buildListQuery({ ...params, page: 1, page_size: 100 });
    return atlasFetch<{ items: SalesOrder[]; page: number; page_size: number; total: number }>(
      `/api/sales-orders${query ? `?${query}` : ""}`,
    );
  },
  update: (id: string, values: SalesOrderFormValues) =>
    atlasApi.patch<SalesOrder, object>("sales-orders", id, salesOrderPayload(values)),
};

export async function listActiveCustomers() {
  const response = await atlasFetch<{ items: Customer[] }>("/api/customers?status=active&page_size=100");
  return response.items;
}

export async function listActiveProducts() {
  const response = await atlasFetch<{ items: Product[] }>("/api/products?status=active&page_size=100");
  return response.items;
}

export function formatSalesOrderStatus(status: SalesOrderStatus) {
  if (status === "open") return "Open";
  if (status === "assigned_to_route") return "Assigned to Route";
  if (status === "invoiced") return "Invoiced";
  return "Cancelled";
}

export function formatSalesOrderMoney(value: string | number | null) {
  if (value === null || value === "") return "Not set";
  const amount = Number(value);
  if (Number.isNaN(amount)) return "Not set";
  return new Intl.NumberFormat("en-US", { currency: "USD", style: "currency" }).format(amount);
}

export function formatSalesOrderPercent(value: string | number | null) {
  if (value === null || value === "") return "—";
  const amount = Number(value);
  if (Number.isNaN(amount)) return "—";
  return `${amount.toFixed(2)}%`;
}

function nullable(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}
