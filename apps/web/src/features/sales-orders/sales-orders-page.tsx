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
import type { Customer } from "@/features/customers/customer-api";
import type { Product } from "@/features/products/product-api";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type SalesOrder,
  type SalesOrderFormErrors,
  type SalesOrderFormValues,
  emptySalesOrderFormValues,
  formatSalesOrderMoney,
  formatSalesOrderPercent,
  formatSalesOrderStatus,
  listActiveCustomers,
  listActiveProducts,
  salesOrderApi,
  salesOrderStatusOptions,
  validateSalesOrderForm,
} from "./sales-order-api";
import { SalesOrderDrawer } from "./sales-order-drawer";

export function SalesOrdersPage() {
  const router = useRouter();
  const toast = useAtlasToast();
  const [orders, setOrders] = useState<SalesOrder[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [formValues, setFormValues] = useState<SalesOrderFormValues>(emptySalesOrderFormValues);
  const [formErrors, setFormErrors] = useState<SalesOrderFormErrors>({});

  async function loadOrders() {
    setIsLoading(true);
    setError(null);
    try {
      const [orderResponse, customerResponse, productResponse] = await Promise.all([
        salesOrderApi.list({ date_from: dateFrom, date_to: dateTo, search, status }),
        listActiveCustomers(),
        listActiveProducts(),
      ]);
      setOrders(orderResponse.items);
      setCustomers(customerResponse);
      setProducts(productResponse);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load sales orders.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadOrders();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [dateFrom, dateTo, search, status]);

  function openCreateDrawer() {
    setFormValues(emptySalesOrderFormValues());
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function saveSalesOrder() {
    const errors = validateSalesOrderForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setIsSaving(true);
    try {
      const created = await salesOrderApi.create(formValues);
      toast.success("Sales Order created.");
      setIsDrawerOpen(false);
      router.push(`/sales-orders/${created.id}`);
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to save Sales Order.");
    } finally {
      setIsSaving(false);
    }
  }

  const rows = useMemo<DataTableRow[]>(
    () =>
      orders.map((order) => ({
        id: order.id,
        href: `/sales-orders/${order.id}`,
        cells: {
          customer: { content: order.customer_name, title: order.customer_name },
          customer_po_number: order.customer_po_number ?? "Not set",
          order_date: order.order_date,
          sales_order_id: order.sales_order_id,
          status: <SalesOrderStatusBadge status={order.status} />,
          total: formatSalesOrderMoney(order.total),
          profit: formatSalesOrderMoney(order.profit),
          margin_percent: formatSalesOrderPercent(order.margin_percent),
        },
      })),
    [orders],
  );

  return (
    <AtlasShell>
      <div className="space-y-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Sales Orders</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Customer demand records. Sales Orders do not affect inventory.
            </p>
          </div>
          <Button onClick={openCreateDrawer} type="button">
            <Plus className="size-4" />
            New Sales Order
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
                  placeholder="Sales Order #, Customer, or Customer PO #"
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
                    {salesOrderStatusOptions.map((option) => (
                      <option key={option} value={option}>
                        {formatSalesOrderStatus(option)}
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
              <AtlasLoadingState body="Loading sales orders." title="Loading sales orders" />
            ) : error ? (
              <AtlasErrorState body={error} onRetry={loadOrders} title="Unable to load sales orders" />
            ) : orders.length === 0 ? (
              <AtlasEmptyState
                action={
                  <Button onClick={openCreateDrawer} type="button">
                    <Plus className="size-4" />
                    New Sales Order
                  </Button>
                }
                body="Create a sales order after adding active customers and products."
                title="No sales orders yet"
              />
            ) : (
              <DataTable
                columns={[
                  { key: "sales_order_id", label: "Sales Order #", className: "w-[150px]" },
                  { key: "customer", label: "Customer" },
                  { key: "customer_po_number", label: "Customer PO #", className: "w-[160px]" },
                  { key: "order_date", label: "Order Date", className: "w-[130px]" },
                  { key: "status", label: "Status", className: "w-[160px]" },
                  { key: "total", label: "Total", className: "w-[120px]" },
                  { key: "profit", label: "Profit", className: "hidden w-[120px] lg:table-cell" },
                  {
                    key: "margin_percent",
                    label: "Margin %",
                    className: "hidden w-[120px] xl:table-cell",
                  },
                ]}
                emptyMessage="No sales orders match these filters."
                rows={rows}
              />
            )}
          </CardContent>
        </Card>
      </div>

      {isDrawerOpen ? (
        <SalesOrderDrawer
          customers={customers}
          errors={formErrors}
          isSaving={isSaving}
          onChange={(values) => {
            setFormValues(values);
            if (Object.keys(formErrors).length > 0) {
              setFormErrors(validateSalesOrderForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={saveSalesOrder}
          products={products}
          values={formValues}
        />
      ) : null}
    </AtlasShell>
  );
}

export function SalesOrderStatusBadge({ status }: { status: SalesOrder["status"] }) {
  const tone = status === "cancelled" ? "red" : status === "open" ? "amber" : "green";
  return <Badge tone={tone}>{formatSalesOrderStatus(status)}</Badge>;
}
