"use client";

import { Plus } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";

import { AtlasEmptyState, AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { DataTable, type DataTableRow } from "@/components/data-table";
import { useAtlasToast } from "@/components/toast-provider";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";
import type { Product } from "@/features/products/product-api";
import type { Vendor } from "@/features/vendors/vendor-api";

import {
  type PurchaseOrder,
  type PurchaseOrderFormErrors,
  type PurchaseOrderFormValues,
  emptyPurchaseOrderFormValues,
  formatMoney,
  formatPurchaseOrderStatus,
  listActiveProducts,
  listActiveVendors,
  purchaseOrderApi,
  purchaseOrderStatusOptions,
  validatePurchaseOrderForm,
} from "./purchase-order-api";
import { PurchaseOrderDrawer } from "./purchase-order-drawer";

export function PurchaseOrdersPage() {
  const router = useRouter();
  const toast = useAtlasToast();
  const [orders, setOrders] = useState<PurchaseOrder[]>([]);
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [formValues, setFormValues] = useState<PurchaseOrderFormValues>(emptyPurchaseOrderFormValues);
  const [formErrors, setFormErrors] = useState<PurchaseOrderFormErrors>({});

  async function loadOrders() {
    setIsLoading(true);
    setError(null);
    try {
      const [poResponse, vendorResponse, productResponse] = await Promise.all([
        purchaseOrderApi.list({
          date_from: dateFrom,
          date_to: dateTo,
          search,
          status,
        }),
        listActiveVendors(),
        listActiveProducts(),
      ]);
      setOrders(poResponse.items);
      setVendors(vendorResponse);
      setProducts(productResponse);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load purchase orders.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadOrders();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dateFrom, dateTo, search, status]);

  function openCreateDrawer() {
    setFormValues(emptyPurchaseOrderFormValues());
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function savePurchaseOrder() {
    const errors = validatePurchaseOrderForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setIsSaving(true);
    try {
      const created = await purchaseOrderApi.create(formValues);
      toast.success("Purchase Order created.");
      setIsDrawerOpen(false);
      router.push(`/purchase-orders/${created.id}`);
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to save Purchase Order.");
    } finally {
      setIsSaving(false);
    }
  }

  const rows = useMemo<DataTableRow[]>(
    () =>
      orders.map((order) => ({
        id: order.id,
        href: `/purchase-orders/${order.id}`,
        cells: {
          fulfillment: `${order.fulfillment_percent}%`,
          order_date: order.order_date,
          po_id: order.po_id,
          progress: order.received_progress,
          status: <PurchaseOrderStatusBadge status={order.status} />,
          total: formatMoney(order.total),
          vendor: { content: order.vendor_name, title: order.vendor_name },
        },
      })),
    [orders],
  );

  return (
    <AtlasShell>
      <div className="space-y-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Purchase Orders</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Buy products from vendors and receive quantities into inventory.
            </p>
          </div>
          <Button onClick={openCreateDrawer} type="button">
            <Plus className="size-4" />
            New Purchase Order
          </Button>
        </div>

        <Card>
          <CardContent className="space-y-4 p-4">
            <div className="grid gap-4">
              <label className="grid min-w-0 gap-1.5 text-sm font-medium text-stone-800">
                Search
                <input
                  className="h-10 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                  onChange={(event) => setSearch(event.target.value)}
                  placeholder="PO Number or Vendor"
                  value={search}
                />
              </label>
              <div className="grid gap-4 md:grid-cols-3">
                <label className="grid min-w-0 gap-1.5 text-sm font-medium text-stone-800">
                  Status
                  <select
                    className="h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                    onChange={(event) => setStatus(event.target.value)}
                    value={status}
                  >
                    <option value="">All statuses</option>
                    {purchaseOrderStatusOptions.map((option) => (
                      <option key={option} value={option}>
                        {formatPurchaseOrderStatus(option)}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="grid min-w-0 gap-1.5 text-sm font-medium text-stone-800">
                  From
                  <input
                    className="h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                    onChange={(event) => setDateFrom(event.target.value)}
                    type="date"
                    value={dateFrom}
                  />
                </label>
                <label className="grid min-w-0 gap-1.5 text-sm font-medium text-stone-800">
                  To
                  <input
                    className="h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                    onChange={(event) => setDateTo(event.target.value)}
                    type="date"
                    value={dateTo}
                  />
                </label>
              </div>
            </div>

            {isLoading ? (
              <AtlasLoadingState body="Loading purchase orders." title="Loading purchase orders" />
            ) : error ? (
              <AtlasErrorState body={error} onRetry={loadOrders} title="Unable to load purchase orders" />
            ) : orders.length === 0 ? (
              <AtlasEmptyState
                action={
                  <Button onClick={openCreateDrawer} type="button">
                    <Plus className="size-4" />
                    New Purchase Order
                  </Button>
                }
                body="Create a purchase order after adding active vendors and products."
                title="No purchase orders yet"
              />
            ) : (
              <DataTable
                columns={[
                  { key: "po_id", label: "PO Number", className: "w-[130px]" },
                  { key: "vendor", label: "Vendor" },
                  { key: "order_date", label: "Order Date", className: "w-[130px]" },
                  { key: "status", label: "Status", className: "w-[170px]" },
                  { key: "total", label: "Total", className: "w-[120px]" },
                  { key: "progress", label: "Received Progress", className: "w-[160px]" },
                  { key: "fulfillment", label: "Fulfillment", className: "w-[120px]" },
                ]}
                emptyMessage="No purchase orders match these filters."
                rows={rows}
              />
            )}
          </CardContent>
        </Card>
      </div>

      {isDrawerOpen ? (
        <PurchaseOrderDrawer
          errors={formErrors}
          isSaving={isSaving}
          onChange={(values) => {
            setFormValues(values);
            if (Object.keys(formErrors).length > 0) {
              setFormErrors(validatePurchaseOrderForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={savePurchaseOrder}
          products={products}
          values={formValues}
          vendors={vendors}
        />
      ) : null}
    </AtlasShell>
  );
}

export function PurchaseOrderStatusBadge({ status }: { status: PurchaseOrder["status"] }) {
  const tone = status === "cancelled" ? "red" : status === "received" ? "green" : "amber";
  return <Badge tone={tone}>{formatPurchaseOrderStatus(status)}</Badge>;
}
