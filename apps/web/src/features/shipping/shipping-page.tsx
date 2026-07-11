"use client";

import { Plus, Route as RouteIcon, X } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import type { DragEvent } from "react";

import { AtlasEmptyState, AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { useAtlasToast } from "@/components/toast-provider";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";
import { cn } from "@/lib/utils";

import { RouteDrawer } from "./route-drawer";
import {
  type ShippingRouteFormErrors,
  type ShippingRouteFormValues,
  type ShippingRouteStatus,
  type ShippingRouteSummary,
  type ShippingSalesOrder,
  emptyShippingRouteFormValues,
  formatShippingMoney,
  formatShippingRouteStatus,
  shippingApi,
  validateShippingRouteForm,
} from "./shipping-api";

export function ShippingPage() {
  const router = useRouter();
  const toast = useAtlasToast();
  const [unassignedOrders, setUnassignedOrders] = useState<ShippingSalesOrder[]>([]);
  const [routes, setRoutes] = useState<ShippingRouteSummary[]>([]);
  const [customerNameFilter, setCustomerNameFilter] = useState("");
  const [selectedOrderIds, setSelectedOrderIds] = useState<Set<string>>(new Set());
  const [dropTargetRouteId, setDropTargetRouteId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSavingRoute, setIsSavingRoute] = useState(false);
  const [routeValues, setRouteValues] = useState<ShippingRouteFormValues>(
    emptyShippingRouteFormValues,
  );
  const [routeErrors, setRouteErrors] = useState<ShippingRouteFormErrors>({});

  async function loadShipping() {
    setIsLoading(true);
    setError(null);
    try {
      const [unassignedResponse, routesResponse] = await Promise.all([
        shippingApi.listUnassignedSalesOrders(),
        shippingApi.listRoutes(),
      ]);
      setUnassignedOrders(unassignedResponse.items);
      setRoutes(routesResponse.items);
      setSelectedOrderIds((current) => {
        const availableIds = new Set(unassignedResponse.items.map((order) => order.id));
        return new Set([...current].filter((orderId) => availableIds.has(orderId)));
      });
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load Shipping.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadShipping();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function openRouteDrawer() {
    setRouteValues(emptyShippingRouteFormValues());
    setRouteErrors({});
    setIsDrawerOpen(true);
  }

  async function saveRoute() {
    const errors = validateShippingRouteForm(routeValues);
    setRouteErrors(errors);
    if (Object.keys(errors).length > 0) return;

    setIsSavingRoute(true);
    try {
      await shippingApi.createRoute(routeValues);
      toast.success("Route created.");
      setIsDrawerOpen(false);
      await loadShipping();
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to save route.");
    } finally {
      setIsSavingRoute(false);
    }
  }

  function toggleOrder(orderId: string) {
    setSelectedOrderIds((current) => {
      const next = new Set(current);
      if (next.has(orderId)) {
        next.delete(orderId);
      } else {
        next.add(orderId);
      }
      return next;
    });
  }

  function dragOrder(event: DragEvent<HTMLTableRowElement>, orderId: string) {
    const orderIds =
      selectedOrderIds.has(orderId) && selectedOrderIds.size > 0
        ? [...selectedOrderIds]
        : [orderId];
    event.dataTransfer.effectAllowed = "move";
    event.dataTransfer.setData("application/json", JSON.stringify({ salesOrderIds: orderIds }));
  }

  async function dropOnRoute(event: DragEvent<HTMLElement>, route: ShippingRouteSummary) {
    event.preventDefault();
    event.stopPropagation();
    setDropTargetRouteId(null);
    if (route.status !== "open") {
      toast.error("Only Open routes can receive sales orders.");
      return;
    }

    const salesOrderIds = getDraggedOrderIds(event);
    if (salesOrderIds.length === 0) return;

    try {
      await shippingApi.assignSalesOrders(route.id, salesOrderIds);
      toast.success("Sales Orders assigned to route.");
      setSelectedOrderIds(new Set());
      await loadShipping();
    } catch (assignError) {
      toast.error(assignError instanceof Error ? assignError.message : "Unable to assign orders.");
    }
  }

  const selectedCount = selectedOrderIds.size;
  const visibleUnassignedOrders = useMemo(() => {
    const query = customerNameFilter.trim().toLowerCase();
    if (!query) return unassignedOrders;
    return unassignedOrders.filter((order) => order.customer_name.toLowerCase().includes(query));
  }, [customerNameFilter, unassignedOrders]);
  const selectedTotal = useMemo(
    () =>
      unassignedOrders
        .filter((order) => selectedOrderIds.has(order.id))
        .reduce((total, order) => total + Number(order.total), 0),
    [selectedOrderIds, unassignedOrders],
  );

  function selectAllVisibleOrders() {
    setSelectedOrderIds(new Set(visibleUnassignedOrders.map((order) => order.id)));
  }

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading route assignments." title="Loading Shipping" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadShipping} title="Unable to load Shipping" />
      ) : (
        <div className="space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Shipping</h1>
              <p className="mt-1 text-sm text-muted-foreground">
                Assign sales orders to delivery routes.
              </p>
            </div>
            <Button onClick={openRouteDrawer} type="button">
              <Plus className="size-4" />
              New Route
            </Button>
          </div>

          <Card>
            <CardContent className="space-y-4 p-4">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div>
                  <h2 className="text-sm font-semibold text-stone-950">
                    Unassigned Sales Orders
                  </h2>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Select Open sales orders, then drag them into an Open route.
                  </p>
                </div>
                <div className="flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
                  {selectedCount > 0 ? (
                    <span>
                      {selectedCount} selected · {formatShippingMoney(selectedTotal)}
                    </span>
                  ) : null}
                  <Button
                    disabled={visibleUnassignedOrders.length === 0}
                    onClick={selectAllVisibleOrders}
                    size="sm"
                    type="button"
                    variant="outline"
                  >
                    Select All
                  </Button>
                  <Button
                    disabled={selectedCount === 0}
                    onClick={() => setSelectedOrderIds(new Set())}
                    size="sm"
                    type="button"
                    variant="outline"
                  >
                    <X className="size-3.5" />
                    Clear Selection
                  </Button>
                </div>
              </div>
              <label className="grid gap-1.5 text-sm font-medium text-stone-800">
                Customer Name
                <input
                  className="h-10 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                  onChange={(event) => setCustomerNameFilter(event.target.value)}
                  placeholder="Search customer name..."
                  value={customerNameFilter}
                />
              </label>
              {unassignedOrders.length === 0 ? (
                <AtlasEmptyState
                  body="Open sales orders that are not assigned to a route will appear here."
                  title="No unassigned sales orders"
                />
              ) : visibleUnassignedOrders.length === 0 ? (
                <AtlasEmptyState
                  body="No unassigned sales orders match this customer name."
                  title="No matching sales orders"
                />
              ) : (
                <UnassignedSalesOrderTable
                  onDragStart={dragOrder}
                  onOpen={(orderId) => router.push(`/sales-orders/${orderId}`)}
                  onToggle={toggleOrder}
                  orders={visibleUnassignedOrders}
                  selectedOrderIds={selectedOrderIds}
                />
              )}
            </CardContent>
          </Card>

          <section className="space-y-3">
            <div>
              <h2 className="text-sm font-semibold text-stone-950">Routes</h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Drop selected sales orders onto an Open route.
              </p>
            </div>
            {routes.length === 0 ? (
              <AtlasEmptyState
                action={
                  <Button onClick={openRouteDrawer} type="button">
                    <Plus className="size-4" />
                    New Route
                  </Button>
                }
                body="Create a route before assigning sales orders."
                title="No routes yet"
              />
            ) : (
              <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
                {routes.map((route) => (
                  <RouteCard
                    isDropTarget={dropTargetRouteId === route.id}
                    key={route.id}
                    onClick={() => router.push(`/shipping/routes/${route.id}`)}
                    onDragLeave={() => setDropTargetRouteId(null)}
                    onDragOver={(event) => {
                      if (route.status === "open") {
                        event.preventDefault();
                        setDropTargetRouteId(route.id);
                      }
                    }}
                    onDrop={(event) => dropOnRoute(event, route)}
                    route={route}
                  />
                ))}
              </div>
            )}
          </section>
        </div>
      )}

      {isDrawerOpen ? (
        <RouteDrawer
          errors={routeErrors}
          isSaving={isSavingRoute}
          onChange={(values) => {
            setRouteValues(values);
            if (Object.keys(routeErrors).length > 0) {
              setRouteErrors(validateShippingRouteForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={saveRoute}
          values={routeValues}
        />
      ) : null}
    </AtlasShell>
  );
}

function UnassignedSalesOrderTable({
  onDragStart,
  onOpen,
  onToggle,
  orders,
  selectedOrderIds,
}: {
  onDragStart: (event: DragEvent<HTMLTableRowElement>, orderId: string) => void;
  onOpen: (orderId: string) => void;
  onToggle: (orderId: string) => void;
  orders: ShippingSalesOrder[];
  selectedOrderIds: Set<string>;
}) {
  return (
    <div className="overflow-hidden">
      <table className="w-full table-fixed border-separate border-spacing-y-3 text-left text-sm">
        <thead>
          <tr>
            <th className="w-[54px] px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground">
              Select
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
            <th className="w-[130px] px-4 pb-1 text-right text-xs font-medium uppercase tracking-normal text-muted-foreground">
              Total
            </th>
            <th className="hidden w-[120px] px-4 pb-1 text-right text-xs font-medium uppercase tracking-normal text-muted-foreground xl:table-cell">
              Profit
            </th>
          </tr>
        </thead>
        <tbody>
          {orders.map((order) => {
            const isSelected = selectedOrderIds.has(order.id);
            return (
              <tr
                className={cn(
                  "h-[76px] cursor-grab rounded-lg bg-background transition hover:bg-stone-50",
                  isSelected && "bg-amber-50 hover:bg-amber-50",
                )}
                draggable
                key={order.id}
                onClick={() => onOpen(order.id)}
                onDragStart={(event) => onDragStart(event, order.id)}
              >
                <td className="border-y border-l border-border px-4 py-3 align-middle first:rounded-l-lg">
                  <input
                    aria-label={`Select Sales Order ${order.sales_order_id}`}
                    checked={isSelected}
                    className="size-4 rounded border-stone-300 text-stone-950"
                    onChange={() => onToggle(order.id)}
                    onClick={(event) => event.stopPropagation()}
                    type="checkbox"
                  />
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
                <td className="rounded-r-lg border-y border-r border-border px-4 py-3 text-right align-middle tabular-nums text-stone-700 xl:rounded-r-none xl:border-r-0">
                  {formatShippingMoney(order.total)}
                </td>
                <td className="hidden rounded-r-lg border-y border-r border-border px-4 py-3 text-right align-middle tabular-nums text-stone-700 xl:table-cell">
                  {formatShippingMoney(order.profit)}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

function RouteCard({
  isDropTarget,
  onClick,
  onDragLeave,
  onDragOver,
  onDrop,
  route,
}: {
  isDropTarget: boolean;
  onClick: () => void;
  onDragLeave: () => void;
  onDragOver: (event: DragEvent<HTMLElement>) => void;
  onDrop: (event: DragEvent<HTMLElement>) => void;
  route: ShippingRouteSummary;
}) {
  return (
    <article
      className={cn(
        "cursor-pointer rounded-lg border border-stone-200 bg-white p-4 transition hover:border-stone-300 hover:bg-stone-50",
        route.status === "open" && "border-dashed",
        isDropTarget && "border-stone-950 bg-stone-50",
      )}
      onClick={onClick}
      onDragLeave={onDragLeave}
      onDragOver={onDragOver}
      onDrop={onDrop}
      role="button"
      tabIndex={0}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <div className="flex min-w-0 items-center gap-2">
            <RouteIcon className="size-4 shrink-0 text-muted-foreground" />
            <h3 className="truncate text-sm font-semibold text-stone-950" title={route.route_name}>
              {route.route_name}
            </h3>
          </div>
          <p className="mt-1 text-sm text-muted-foreground">{route.route_date}</p>
        </div>
        <ShippingRouteStatusBadge status={route.status} />
      </div>
      <dl className="mt-4 grid grid-cols-2 gap-3 text-sm">
        <div>
          <dt className="text-xs font-medium uppercase tracking-normal text-muted-foreground">Orders</dt>
          <dd className="mt-1 font-semibold text-stone-950">{route.assigned_order_count}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-normal text-muted-foreground">Customers</dt>
          <dd className="mt-1 font-semibold text-stone-950">{route.customers_in_route}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-normal text-muted-foreground">Value</dt>
          <dd className="mt-1 font-semibold text-stone-950">
            {formatShippingMoney(route.total_route_value)}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-normal text-muted-foreground">Profit</dt>
          <dd className="mt-1 font-semibold text-stone-950">
            {formatShippingMoney(route.total_route_profit)}
          </dd>
        </div>
      </dl>
      {route.notes ? (
        <p className="mt-4 line-clamp-2 text-sm leading-6 text-muted-foreground" title={route.notes}>
          {route.notes}
        </p>
      ) : null}
    </article>
  );
}

export function ShippingRouteStatusBadge({ status }: { status: ShippingRouteStatus }) {
  const tone = status === "open" ? "amber" : status === "closed" ? "green" : "red";
  return <Badge tone={tone}>{formatShippingRouteStatus(status)}</Badge>;
}

function getDraggedOrderIds(event: DragEvent<HTMLElement>) {
  const raw = event.dataTransfer.getData("application/json");
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw) as { salesOrderIds?: unknown };
    if (!Array.isArray(parsed.salesOrderIds)) return [];
    return parsed.salesOrderIds.filter((orderId): orderId is string => typeof orderId === "string");
  } catch {
    return [];
  }
}
