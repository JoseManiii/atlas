import {
  apiUrl,
  atlasApi,
  atlasFetch,
  buildListQuery,
  defaultCompanyId,
  defaultUserId,
} from "@/lib/api-client";

export const shippingRouteStatusOptions = ["open", "closed", "cancelled"] as const;

export type ShippingRouteStatus = (typeof shippingRouteStatusOptions)[number];

export type ShippingSalesOrder = {
  customer_id: string;
  customer_name: string;
  customer_po_number: string | null;
  id: string;
  order_date: string;
  profit: string;
  margin_percent: string;
  sales_order_id: string;
  sequence: number | null;
  total: string;
};

export type ShippingRouteSummary = {
  assigned_order_count: number;
  company_id: string;
  created_at: string;
  id: string;
  notes: string | null;
  route_date: string;
  route_name: string;
  status: ShippingRouteStatus;
  customers_in_route: number;
  total_route_value: string;
  total_route_profit: string;
  updated_at: string;
};

export type ShippingRouteDetail = ShippingRouteSummary & {
  sales_orders: ShippingSalesOrder[];
};

export type ShippingPage<T> = {
  items: T[];
  page: number;
  page_size: number;
  total: number;
};

export type ShippingRouteFormValues = {
  notes: string;
  route_date: string;
  route_name: string;
  status: ShippingRouteStatus;
};

export type ShippingRouteFormErrors = Partial<Record<keyof ShippingRouteFormValues, string>>;

export function emptyShippingRouteFormValues(): ShippingRouteFormValues {
  return {
    notes: "",
    route_date: new Date().toISOString().slice(0, 10),
    route_name: "",
    status: "open",
  };
}

export function validateShippingRouteForm(values: ShippingRouteFormValues) {
  const errors: ShippingRouteFormErrors = {};
  if (!values.route_name.trim()) {
    errors.route_name = "Route Name is required.";
  }
  if (!values.route_date) {
    errors.route_date = "Route Date is required.";
  }
  return errors;
}

export function shippingRoutePayload(values: ShippingRouteFormValues) {
  return {
    notes: nullable(values.notes),
    route_date: values.route_date,
    route_name: values.route_name.trim(),
    status: values.status,
  };
}

export const shippingApi = {
  assignSalesOrders: (routeId: string, salesOrderIds: string[]) =>
    atlasFetch<ShippingRouteDetail>(`/api/shipping/routes/${routeId}/assign`, {
      body: JSON.stringify({ sales_order_ids: salesOrderIds }),
      method: "POST",
    }),
  createRoute: (values: ShippingRouteFormValues) =>
    atlasApi.create<ShippingRouteDetail, object>("shipping/routes", shippingRoutePayload(values)),
  deleteRoute: (routeId: string) =>
    atlasFetch<void>(`/api/shipping/routes/${routeId}`, { method: "DELETE" }),
  downloadRoutePdf: async (routeId: string, routeName: string) => {
    const response = await fetch(`${apiUrl}/api/shipping/routes/${routeId}/pdf`, {
      headers: {
        "X-Company-Id": defaultCompanyId,
        "X-User-Id": defaultUserId,
      },
    });
    if (!response.ok) {
      const errorBody = await response.json().catch(() => null);
      throw new Error(errorBody?.detail ?? "Unable to download Route PDF.");
    }
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${safeFileName(routeName)}.pdf`;
    link.click();
    window.URL.revokeObjectURL(url);
  },
  listRoutes: () => {
    const query = buildListQuery({ page: 1, page_size: 100 });
    return atlasFetch<ShippingPage<ShippingRouteSummary>>(
      `/api/shipping/routes${query ? `?${query}` : ""}`,
    );
  },
  listUnassignedSalesOrders: () => {
    const query = buildListQuery({ page: 1, page_size: 100 });
    return atlasFetch<ShippingPage<ShippingSalesOrder>>(
      `/api/shipping/unassigned-sales-orders${query ? `?${query}` : ""}`,
    );
  },
  routeDetail: (routeId: string) =>
    atlasFetch<ShippingRouteDetail>(`/api/shipping/routes/${routeId}`),
  updateRoute: (routeId: string, values: ShippingRouteFormValues) =>
    atlasApi.patch<ShippingRouteDetail, object>(
      "shipping/routes",
      routeId,
      shippingRoutePayload(values),
    ),
  updateRouteSequence: (routeId: string, salesOrderIds: string[]) =>
    atlasFetch<ShippingRouteDetail>(`/api/shipping/routes/${routeId}/sequence`, {
      body: JSON.stringify({ sales_order_ids: salesOrderIds }),
      method: "PATCH",
    }),
};

export function formatShippingMoney(value: string | number | null) {
  if (value === null || value === "") return "Not set";
  const amount = Number(value);
  if (Number.isNaN(amount)) return "Not set";
  return new Intl.NumberFormat("en-US", { currency: "USD", style: "currency" }).format(amount);
}

export function formatShippingPercent(value: string | number | null) {
  if (value === null || value === "") return "—";
  const amount = Number(value);
  if (Number.isNaN(amount)) return "—";
  return `${amount.toFixed(2)}%`;
}

export function formatShippingRouteStatus(status: ShippingRouteStatus) {
  if (status === "open") return "Open";
  if (status === "closed") return "Closed";
  return "Cancelled";
}

export function formatShippingRouteDate(value: string) {
  return value;
}

function nullable(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}

function safeFileName(value: string) {
  return value.trim().replace(/[^a-zA-Z0-9._-]+/g, "-") || "route";
}
