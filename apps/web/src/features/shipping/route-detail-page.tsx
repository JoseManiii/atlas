"use client";

import { ArrowDown, ArrowLeft, ArrowUp, Download, GripVertical, Pencil, Trash2 } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import type { DragEvent } from "react";

import { AtlasEmptyState, AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { useAtlasToast } from "@/components/toast-provider";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";
import { cn } from "@/lib/utils";

import { RouteDrawer } from "./route-drawer";
import { ShippingRouteStatusBadge } from "./shipping-page";
import {
  type ShippingRouteDetail,
  type ShippingRouteFormErrors,
  type ShippingRouteFormValues,
  type ShippingSalesOrder,
  formatShippingMoney,
  formatShippingPercent,
  shippingApi,
  validateShippingRouteForm,
} from "./shipping-api";

export function RouteDetailPage({ routeId }: { routeId: string }) {
  const router = useRouter();
  const toast = useAtlasToast();
  const [route, setRoute] = useState<ShippingRouteDetail | null>(null);
  const [draggedOrderId, setDraggedOrderId] = useState<string | null>(null);
  const [dragTargetOrderId, setDragTargetOrderId] = useState<string | null>(null);
  const [editValues, setEditValues] = useState<ShippingRouteFormValues | null>(null);
  const [editErrors, setEditErrors] = useState<ShippingRouteFormErrors>({});
  const [isLoading, setIsLoading] = useState(true);
  const [isReordering, setIsReordering] = useState(false);
  const [isSavingEdit, setIsSavingEdit] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadRoute() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await shippingApi.routeDetail(routeId);
      setRoute(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load route.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadRoute();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [routeId]);

  async function persistOrder(nextOrders: ShippingSalesOrder[]) {
    if (!route || route.status !== "open") return;
    setIsReordering(true);
    try {
      const updated = await shippingApi.updateRouteSequence(
        route.id,
        nextOrders.map((order) => order.id),
      );
      setRoute(updated);
      toast.success("Route order updated.");
    } catch (reorderError) {
      toast.error(reorderError instanceof Error ? reorderError.message : "Unable to reorder route.");
    } finally {
      setIsReordering(false);
    }
  }

  function moveOrder(orderId: string, direction: "up" | "down") {
    if (!route || isReordering) return;
    const currentIndex = route.sales_orders.findIndex((order) => order.id === orderId);
    const nextIndex = direction === "up" ? currentIndex - 1 : currentIndex + 1;
    if (currentIndex < 0 || nextIndex < 0 || nextIndex >= route.sales_orders.length) return;
    const nextOrders = [...route.sales_orders];
    const [movedOrder] = nextOrders.splice(currentIndex, 1);
    nextOrders.splice(nextIndex, 0, movedOrder);
    void persistOrder(nextOrders);
  }

  function dropOrder(event: DragEvent<HTMLTableRowElement>, targetOrderId: string) {
    event.preventDefault();
    setDragTargetOrderId(null);
    if (!route || !draggedOrderId || draggedOrderId === targetOrderId || isReordering) return;
    const currentIndex = route.sales_orders.findIndex((order) => order.id === draggedOrderId);
    const targetIndex = route.sales_orders.findIndex((order) => order.id === targetOrderId);
    if (currentIndex < 0 || targetIndex < 0) return;
    const nextOrders = [...route.sales_orders];
    const [movedOrder] = nextOrders.splice(currentIndex, 1);
    nextOrders.splice(targetIndex, 0, movedOrder);
    setDraggedOrderId(null);
    void persistOrder(nextOrders);
  }

  function openEditDrawer() {
    if (!route) return;
    if (route.status !== "open") {
      toast.error("Only Open routes can be edited.");
      return;
    }
    setEditValues({
      notes: route.notes ?? "",
      route_date: route.route_date,
      route_name: route.route_name,
      status: route.status,
    });
    setEditErrors({});
  }

  async function saveRouteEdit() {
    if (!route || !editValues) return;
    const errors = validateShippingRouteForm(editValues);
    setEditErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setIsSavingEdit(true);
    try {
      const updated = await shippingApi.updateRoute(route.id, editValues);
      setRoute(updated);
      setEditValues(null);
      toast.success("Route updated.");
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to update route.");
    } finally {
      setIsSavingEdit(false);
    }
  }

  async function deleteRoute() {
    if (!route) return;
    const confirmed = window.confirm(
      "Delete this route? Sales Orders assigned to this route will return to the unassigned list.",
    );
    if (!confirmed) return;
    setIsDeleting(true);
    try {
      await shippingApi.deleteRoute(route.id);
      toast.success("Route deleted. Sales Orders returned to unassigned.");
      router.push("/shipping");
    } catch (deleteError) {
      toast.error(deleteError instanceof Error ? deleteError.message : "Unable to delete route.");
    } finally {
      setIsDeleting(false);
    }
  }

  async function downloadRoutePdf() {
    if (!route) return;
    try {
      await shippingApi.downloadRoutePdf(route.id, route.route_name);
    } catch (downloadError) {
      toast.error(downloadError instanceof Error ? downloadError.message : "Unable to download Route PDF.");
    }
  }

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading route details." title="Loading route" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadRoute} title="Unable to load route" />
      ) : route ? (
        <div className="space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Link
                className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-stone-950"
                href="/shipping"
              >
                <ArrowLeft className="size-4" />
                Shipping
              </Link>
              <div className="mt-3 flex flex-wrap items-center gap-3">
                <h1 className="text-2xl font-semibold tracking-normal text-stone-950">
                  {route.route_name}
                </h1>
                <ShippingRouteStatusBadge status={route.status} />
              </div>
              <p className="mt-1 text-sm text-muted-foreground">{route.route_date}</p>
              {route.notes ? (
                <p className="mt-2 max-w-2xl text-sm leading-6 text-stone-700">{route.notes}</p>
              ) : null}
            </div>
            <div className="flex flex-wrap gap-2">
              {route.status === "open" ? (
                <Button onClick={openEditDrawer} type="button" variant="outline">
                  <Pencil className="size-4" />
                  Edit Route
                </Button>
              ) : null}
              {route.status !== "cancelled" && route.assigned_order_count > 0 ? (
                <Button onClick={downloadRoutePdf} type="button" variant="outline">
                  <Download className="size-4" />
                  Download Route PDF
                </Button>
              ) : null}
              {route.status !== "cancelled" ? (
                <Button disabled={isDeleting} onClick={deleteRoute} type="button" variant="outline">
                  <Trash2 className="size-4" />
                  Delete Route
                </Button>
              ) : null}
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-4">
            <Metric label="Assigned Sales Orders" value={String(route.assigned_order_count)} />
            <Metric label="Customers in Route" value={String(route.customers_in_route)} />
            <Metric label="Route Value" value={formatShippingMoney(route.total_route_value)} />
            <Metric label="Route Profit" value={formatShippingMoney(route.total_route_profit)} />
          </div>

          <Card>
            <CardContent className="space-y-4 p-4">
              <div>
                <h2 className="text-sm font-semibold text-stone-950">Assigned Sales Orders</h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  {route.status === "open"
                    ? "Drag rows or use Move controls to set the route order."
                    : "Closed and Cancelled routes cannot be reordered."}
                </p>
              </div>

              {route.sales_orders.length === 0 ? (
                <AtlasEmptyState
                  body="Assign Open sales orders from the Shipping page."
                  title="No sales orders assigned"
                />
              ) : (
                <RouteSalesOrderTable
                  canReorder={route.status === "open" && !isReordering}
                  draggedOrderId={draggedOrderId}
                  dragTargetOrderId={dragTargetOrderId}
                  onDragEnd={() => {
                    setDraggedOrderId(null);
                    setDragTargetOrderId(null);
                  }}
                  onDragOver={(event, orderId) => {
                    if (route.status !== "open") return;
                    event.preventDefault();
                    setDragTargetOrderId(orderId);
                  }}
                  onDragStart={(orderId) => setDraggedOrderId(orderId)}
                  onDrop={dropOrder}
                  onMove={moveOrder}
                  onOpen={(salesOrderId) => router.push(`/sales-orders/${salesOrderId}`)}
                  orders={route.sales_orders}
                />
              )}
            </CardContent>
          </Card>

          {editValues ? (
            <RouteDrawer
              errors={editErrors}
              isSaving={isSavingEdit}
              onChange={(values) => {
                setEditValues(values);
                if (Object.keys(editErrors).length > 0) {
                  setEditErrors(validateShippingRouteForm(values));
                }
              }}
              onClose={() => setEditValues(null)}
              onSubmit={saveRouteEdit}
              submitLabel="Save Changes"
              subtitle="Update route details without changing assigned sales orders."
              title="Edit Route"
              values={editValues}
            />
          ) : null}
        </div>
      ) : null}
    </AtlasShell>
  );
}

function RouteSalesOrderTable({
  canReorder,
  draggedOrderId,
  dragTargetOrderId,
  onDragEnd,
  onDragOver,
  onDragStart,
  onDrop,
  onMove,
  onOpen,
  orders,
}: {
  canReorder: boolean;
  draggedOrderId: string | null;
  dragTargetOrderId: string | null;
  onDragEnd: () => void;
  onDragOver: (event: DragEvent<HTMLTableRowElement>, orderId: string) => void;
  onDragStart: (orderId: string) => void;
  onDrop: (event: DragEvent<HTMLTableRowElement>, orderId: string) => void;
  onMove: (orderId: string, direction: "up" | "down") => void;
  onOpen: (salesOrderId: string) => void;
  orders: ShippingSalesOrder[];
}) {
  return (
    <div className="overflow-hidden">
      <table className="w-full table-fixed border-separate border-spacing-y-3 text-left text-sm">
        <thead>
          <tr>
            <th className="w-[64px] px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground">
              Order
            </th>
            <th className="w-[140px] px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground">
              Sales Order
            </th>
            <th className="px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground">
              Customer
            </th>
            <th className="hidden w-[160px] px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground md:table-cell">
              Customer PO
            </th>
            <th className="hidden w-[130px] px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground lg:table-cell">
              Order Date
            </th>
            <th className="w-[120px] px-4 pb-1 text-right text-xs font-medium uppercase tracking-normal text-muted-foreground">
              Total
            </th>
            <th className="hidden w-[120px] px-4 pb-1 text-right text-xs font-medium uppercase tracking-normal text-muted-foreground xl:table-cell">
              Profit
            </th>
            <th className="hidden w-[120px] px-4 pb-1 text-right text-xs font-medium uppercase tracking-normal text-muted-foreground 2xl:table-cell">
              Margin %
            </th>
            <th className="w-[140px] px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground">
              Move
            </th>
          </tr>
        </thead>
        <tbody>
          {orders.map((order, index) => (
            <tr
              className={cn(
                "h-[76px] cursor-pointer rounded-lg bg-background transition hover:bg-stone-50",
                draggedOrderId === order.id && "opacity-60",
                dragTargetOrderId === order.id && "bg-stone-50",
              )}
              draggable={canReorder}
              key={order.id}
              onClick={() => onOpen(order.id)}
              onDragEnd={onDragEnd}
              onDragOver={(event) => onDragOver(event, order.id)}
              onDragStart={() => onDragStart(order.id)}
              onDrop={(event) => onDrop(event, order.id)}
            >
              <td className="rounded-l-lg border-y border-l border-border px-4 py-3 align-middle font-medium text-stone-950">
                <span className="inline-flex items-center gap-2">
                  <GripVertical className="size-4 text-muted-foreground" />
                  {index + 1}
                </span>
              </td>
              <td className="border-y border-border px-4 py-3 align-middle font-medium text-stone-950">
                {order.sales_order_id}
              </td>
              <td className="border-y border-border px-4 py-3 align-middle">
                <div className="truncate text-stone-700" title={order.customer_name}>
                  {order.customer_name}
                </div>
              </td>
              <td className="hidden border-y border-border px-4 py-3 align-middle md:table-cell">
                <div className="truncate text-stone-700" title={order.customer_po_number ?? "Not set"}>
                  {order.customer_po_number ?? "Not set"}
                </div>
              </td>
              <td className="hidden border-y border-border px-4 py-3 align-middle text-stone-700 lg:table-cell">
                {order.order_date}
              </td>
              <td className="border-y border-border px-4 py-3 text-right align-middle tabular-nums text-stone-700">
                {formatShippingMoney(order.total)}
              </td>
              <td className="hidden border-y border-border px-4 py-3 text-right align-middle tabular-nums text-stone-700 xl:table-cell">
                {formatShippingMoney(order.profit)}
              </td>
              <td className="hidden border-y border-border px-4 py-3 text-right align-middle tabular-nums text-stone-700 2xl:table-cell">
                {formatShippingPercent(order.margin_percent)}
              </td>
              <td className="rounded-r-lg border-y border-r border-border px-4 py-3 align-middle">
                <div className="flex gap-1">
                  <Button
                    aria-label={`Move Sales Order ${order.sales_order_id} up`}
                    disabled={!canReorder || index === 0}
                    onClick={(event) => {
                      event.stopPropagation();
                      onMove(order.id, "up");
                    }}
                    size="icon"
                    type="button"
                    variant="ghost"
                  >
                    <ArrowUp className="size-4" />
                  </Button>
                  <Button
                    aria-label={`Move Sales Order ${order.sales_order_id} down`}
                    disabled={!canReorder || index === orders.length - 1}
                    onClick={(event) => {
                      event.stopPropagation();
                      onMove(order.id, "down");
                    }}
                    size="icon"
                    type="button"
                    variant="ghost"
                  >
                    <ArrowDown className="size-4" />
                  </Button>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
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
