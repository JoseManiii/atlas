"use client";

import { ArrowLeft, Download, Pencil, XCircle } from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { DataTable, type DataTableRow } from "@/components/data-table";
import { useAtlasToast } from "@/components/toast-provider";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import type { Customer } from "@/features/customers/customer-api";
import type { Product } from "@/features/products/product-api";
import { formatUnitType } from "@/features/products/product-api";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type SalesOrder,
  type SalesOrderFormErrors,
  type SalesOrderFormValues,
  formValuesFromSalesOrder,
  formatSalesOrderMoney,
  formatSalesOrderPercent,
  listActiveCustomers,
  listActiveProducts,
  salesOrderApi,
  validateSalesOrderForm,
} from "./sales-order-api";
import { SalesOrderDrawer } from "./sales-order-drawer";
import { SalesOrderStatusBadge } from "./sales-orders-page";

export function SalesOrderDetailPage({ salesOrderId }: { salesOrderId: string }) {
  const toast = useAtlasToast();
  const [order, setOrder] = useState<SalesOrder | null>(null);
  const [editValues, setEditValues] = useState<SalesOrderFormValues | null>(null);
  const [editErrors, setEditErrors] = useState<SalesOrderFormErrors>({});
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isEditDrawerOpen, setIsEditDrawerOpen] = useState(false);
  const [isSavingEdit, setIsSavingEdit] = useState(false);
  const [isCancelling, setIsCancelling] = useState(false);

  async function loadOrder() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await salesOrderApi.detail(salesOrderId);
      setOrder(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load sales order.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadOrder();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [salesOrderId]);

  const canEdit = order?.status === "open";
  const canDownloadPdf = order?.status === "open" || order?.status === "assigned_to_route";

  async function openEditDrawer() {
    if (!order) return;
    if (!canEdit) {
      toast.error("Only Open sales orders can be edited.");
      return;
    }
    try {
      const [customerResponse, productResponse] = await Promise.all([
        customers.length > 0 ? Promise.resolve(customers) : listActiveCustomers(),
        products.length > 0 ? Promise.resolve(products) : listActiveProducts(),
      ]);
      setCustomers(customerResponse);
      setProducts(productResponse);
      setEditValues(formValuesFromSalesOrder(order));
      setEditErrors({});
      setIsEditDrawerOpen(true);
    } catch (loadError) {
      toast.error(loadError instanceof Error ? loadError.message : "Unable to load edit options.");
    }
  }

  async function saveEdit() {
    if (!order || !editValues) return;
    const nextErrors = validateSalesOrderForm(editValues);
    setEditErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;

    setIsSavingEdit(true);
    try {
      const updated = await salesOrderApi.update(order.id, editValues);
      setOrder(updated);
      setIsEditDrawerOpen(false);
      toast.success("Sales Order updated.");
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to update Sales Order.");
    } finally {
      setIsSavingEdit(false);
    }
  }

  async function cancelOrder() {
    if (!order) return;
    const confirmed = window.confirm(
      "Cancel this sales order? This action will lock the order from editing.",
    );
    if (!confirmed) return;
    setIsCancelling(true);
    try {
      const updated = await salesOrderApi.cancel(order.id);
      setOrder(updated);
      toast.success("Sales Order cancelled.");
    } catch (cancelError) {
      toast.error(cancelError instanceof Error ? cancelError.message : "Unable to cancel Sales Order.");
    } finally {
      setIsCancelling(false);
    }
  }

  async function downloadPdf() {
    if (!order) return;
    try {
      await salesOrderApi.downloadPdf(order.id, order.sales_order_id);
    } catch (downloadError) {
      toast.error(downloadError instanceof Error ? downloadError.message : "Unable to download PDF.");
    }
  }

  const rows = useMemo<DataTableRow[]>(
    () =>
      (order?.lines ?? []).map((line) => ({
        id: line.id,
        href: `/sales-orders/${salesOrderId}`,
        cells: {
          line_total: formatSalesOrderMoney(line.line_total),
          line_profit: formatSalesOrderMoney(line.line_profit),
          average_unit_cost: formatSalesOrderMoney(line.average_unit_cost),
          product: { content: line.product_name, title: line.product_name },
          quantity_ordered: line.quantity_ordered,
          sales_price: formatSalesOrderMoney(line.sales_price),
          sku: line.sku,
          unit_type: formatUnitType(line.unit_type as "unit" | "box" | "master"),
        },
      })),
    [order, salesOrderId],
  );

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading sales order details." title="Loading sales order" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadOrder} title="Unable to load sales order" />
      ) : order ? (
        <div className="space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Link
                className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-stone-950"
                href="/sales-orders"
              >
                <ArrowLeft className="size-4" />
                Sales Orders
              </Link>
              <div className="mt-3 flex flex-wrap items-center gap-3">
                <h1 className="text-2xl font-semibold tracking-normal text-stone-950">
                  {order.sales_order_id}
                </h1>
                <SalesOrderStatusBadge status={order.status} />
              </div>
              <p className="mt-1 text-sm text-muted-foreground">
                {order.customer_name} · {order.order_date}
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              {canDownloadPdf ? (
                <Button onClick={downloadPdf} type="button" variant="outline">
                  <Download className="size-4" />
                  Download PDF
                </Button>
              ) : null}
              {canEdit ? (
                <Button onClick={openEditDrawer} type="button" variant="outline">
                  <Pencil className="size-4" />
                  Edit
                </Button>
              ) : null}
              {order.status === "open" ? (
                <Button disabled={isCancelling} onClick={cancelOrder} type="button" variant="outline">
                  <XCircle className="size-4" />
                  Cancel
                </Button>
              ) : null}
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-4">
            <Metric label="Total" value={formatSalesOrderMoney(order.total)} />
            <Metric label="Estimated Cost" value={formatSalesOrderMoney(order.estimated_cost)} />
            <Metric label="Profit" value={formatSalesOrderMoney(order.profit)} />
            <Metric label="Margin %" value={formatSalesOrderPercent(order.margin_percent)} />
          </div>

          <Card>
            <CardContent className="space-y-4 p-4">
              <div>
                <h2 className="text-sm font-semibold text-stone-950">Line Items</h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  Sales Orders record customer demand and do not affect inventory.
                </p>
              </div>
              <DataTable
                columns={[
                  { key: "sku", label: "SKU", className: "w-[130px]" },
                  { key: "product", label: "Product Name" },
                  { key: "unit_type", label: "Unit Type", className: "w-[110px]" },
                  { key: "quantity_ordered", label: "Quantity Ordered", className: "w-[160px]" },
                  { key: "sales_price", label: "Sales Price", className: "w-[120px]" },
                  {
                    key: "average_unit_cost",
                    label: "Average Cost",
                    className: "hidden w-[130px] lg:table-cell",
                  },
                  { key: "line_profit", label: "Line Profit", className: "hidden w-[120px] xl:table-cell" },
                  { key: "line_total", label: "Line Total", className: "w-[120px]" },
                ]}
                emptyMessage="No lines."
                rows={rows}
              />
            </CardContent>
          </Card>

          {order.notes ? (
            <Card>
              <CardContent className="p-4">
                <h2 className="text-sm font-semibold text-stone-950">Notes</h2>
                <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-stone-700">{order.notes}</p>
              </CardContent>
            </Card>
          ) : null}

          {isEditDrawerOpen && editValues ? (
            <SalesOrderDrawer
              customers={customers}
              errors={editErrors}
              isSaving={isSavingEdit}
              onChange={(values) => {
                setEditValues(values);
                if (Object.keys(editErrors).length > 0) {
                  setEditErrors(validateSalesOrderForm(values));
                }
              }}
              onClose={() => setIsEditDrawerOpen(false)}
              onSubmit={saveEdit}
              products={products}
              salesOrderNumber={order.sales_order_id}
              submitLabel="Save Changes"
              subtitle="Only Open sales orders can be edited."
              title="Edit Sales Order"
              values={editValues}
            />
          ) : null}
        </div>
      ) : null}
    </AtlasShell>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-stone-200 bg-white p-4">
      <p className="text-xs font-medium uppercase tracking-normal text-muted-foreground">{label}</p>
      <p className="mt-2 truncate text-xl font-semibold text-stone-950" title={value}>
        {value}
      </p>
    </div>
  );
}
