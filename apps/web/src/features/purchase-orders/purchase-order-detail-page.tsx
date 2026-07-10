"use client";

import { ArrowLeft, Download, PackageCheck, Pencil, X, XCircle } from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useRef, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";

import { AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { DataTable, type DataTableRow } from "@/components/data-table";
import { TextField } from "@/components/form-fields";
import { useAtlasToast } from "@/components/toast-provider";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import type { Product } from "@/features/products/product-api";
import type { Vendor } from "@/features/vendors/vendor-api";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type PurchaseOrder,
  type PurchaseOrderFormErrors,
  type PurchaseOrderFormValues,
  formatMoney,
  formValuesFromPurchaseOrder,
  listActiveProducts,
  listActiveVendors,
  purchaseOrderApi,
  remainingQuantity,
  validatePurchaseOrderForm,
} from "./purchase-order-api";
import { PurchaseOrderDrawer } from "./purchase-order-drawer";
import { PurchaseOrderStatusBadge } from "./purchase-orders-page";

export function PurchaseOrderDetailPage({ purchaseOrderId }: { purchaseOrderId: string }) {
  const toast = useAtlasToast();
  const [order, setOrder] = useState<PurchaseOrder | null>(null);
  const [receiveValues, setReceiveValues] = useState<Record<string, string>>({});
  const [receiveCosts, setReceiveCosts] = useState<Record<string, string>>({});
  const [vendorInvoiceNumber, setVendorInvoiceNumber] = useState("");
  const [receiveErrors, setReceiveErrors] = useState<Record<string, string>>({});
  const [editValues, setEditValues] = useState<PurchaseOrderFormValues | null>(null);
  const [editErrors, setEditErrors] = useState<PurchaseOrderFormErrors>({});
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [isEditDrawerOpen, setIsEditDrawerOpen] = useState(false);
  const [isReceiveDrawerOpen, setIsReceiveDrawerOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isSavingEdit, setIsSavingEdit] = useState(false);
  const [isReceiving, setIsReceiving] = useState(false);

  async function loadOrder() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await purchaseOrderApi.detail(purchaseOrderId);
      setOrder(response);
      setReceiveValues(
        Object.fromEntries(response.lines.map((line) => [line.id, remainingQuantity(line).toString()])),
      );
      setReceiveCosts(Object.fromEntries(response.lines.map((line) => [line.id, line.unit_cost])));
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load purchase order.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadOrder();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [purchaseOrderId]);

  const canReceive = order?.status === "open" || order?.status === "partially_received";
  const canDownloadPdf = order?.status === "open" || order?.status === "partially_received";
  const canEdit =
    order?.status === "open" && order.lines.every((line) => Number(line.quantity_received) === 0);

  async function openEditDrawer() {
    if (!order) return;
    if (!canEdit) {
      toast.error("Only Open purchase orders can be edited.");
      return;
    }
    try {
      const [vendorResponse, productResponse] = await Promise.all([
        vendors.length > 0 ? Promise.resolve(vendors) : listActiveVendors(),
        products.length > 0 ? Promise.resolve(products) : listActiveProducts(),
      ]);
      setVendors(vendorResponse);
      setProducts(productResponse);
      setEditValues(formValuesFromPurchaseOrder(order));
      setEditErrors({});
      setIsEditDrawerOpen(true);
    } catch (loadError) {
      toast.error(loadError instanceof Error ? loadError.message : "Unable to load edit options.");
    }
  }

  async function saveEdit() {
    if (!order || !editValues) return;
    const nextErrors = validatePurchaseOrderForm(editValues);
    setEditErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;

    setIsSavingEdit(true);
    try {
      const updated = await purchaseOrderApi.update(order.id, editValues);
      setOrder(updated);
      setReceiveValues(
        Object.fromEntries(updated.lines.map((line) => [line.id, remainingQuantity(line).toString()])),
      );
      setReceiveCosts(Object.fromEntries(updated.lines.map((line) => [line.id, line.unit_cost])));
      setIsEditDrawerOpen(false);
      toast.success("Purchase Order updated.");
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to update Purchase Order.");
    } finally {
      setIsSavingEdit(false);
    }
  }

  function openReceiveDrawer() {
    if (!order) return;
    setVendorInvoiceNumber("");
    setReceiveErrors({});
    setReceiveValues(
      Object.fromEntries(order.lines.map((line) => [line.id, remainingQuantity(line).toString()])),
    );
    setReceiveCosts(Object.fromEntries(order.lines.map((line) => [line.id, line.unit_cost])));
    setIsReceiveDrawerOpen(true);
  }

  async function receiveProducts() {
    if (!order || !canReceive) return;
    const nextErrors: Record<string, string> = {};
    if (!vendorInvoiceNumber.trim()) {
      nextErrors.vendor_invoice_number = "Vendor Invoice Number is required.";
    }
    const lines = order.lines
      .map((line) => ({
        costText: receiveCosts[line.id] ?? "",
        line,
        quantity: Number(receiveValues[line.id] || 0),
      }))
      .filter(({ quantity }) => quantity > 0);
    if (lines.length === 0) {
      nextErrors.quantity = "Enter at least one receive quantity.";
    }
    const invalidLine = lines.find(({ line, quantity }) => quantity > remainingQuantity(line));
    if (invalidLine) {
      nextErrors[invalidLine.line.id] = "Cannot exceed remaining quantity.";
    }
    for (const { costText, line } of lines) {
      if (costText === "") {
        nextErrors[`${line.id}.cost`] = "Received Unit Cost is required.";
      } else if (Number(costText) < 0 || Number.isNaN(Number(costText))) {
        nextErrors[`${line.id}.cost`] = "Received Unit Cost must be zero or greater.";
      }
    }
    setReceiveErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) {
      return;
    }

    setIsReceiving(true);
    try {
      const updated = await purchaseOrderApi.receive(
        order.id,
        vendorInvoiceNumber,
        lines.map(({ costText, line, quantity }) => ({
          line_id: line.id,
          quantity_received: quantity,
          received_unit_cost: Number(costText),
        })),
      );
      setOrder(updated);
      setReceiveValues(
        Object.fromEntries(updated.lines.map((line) => [line.id, remainingQuantity(line).toString()])),
      );
      setReceiveCosts(Object.fromEntries(updated.lines.map((line) => [line.id, line.unit_cost])));
      setIsReceiveDrawerOpen(false);
      toast.success("Products received.");
    } catch (receiveError) {
      toast.error(receiveError instanceof Error ? receiveError.message : "Unable to receive products.");
    } finally {
      setIsReceiving(false);
    }
  }

  async function closeOrder() {
    if (!order) return;
    const confirmed = window.confirm(
      "Close this PO? Remaining quantities will not be received on this Purchase Order.",
    );
    if (!confirmed) return;
    const updated = await purchaseOrderApi.close(order.id);
    setOrder(updated);
    toast.success("Purchase Order closed.");
  }

  async function cancelOrder() {
    if (!order) return;
    const confirmed = window.confirm("Cancel this PO? Cancelled POs cannot be received.");
    if (!confirmed) return;
    const updated = await purchaseOrderApi.cancel(order.id);
    setOrder(updated);
    toast.success("Purchase Order cancelled.");
  }

  async function downloadPdf() {
    if (!order) return;
    try {
      await purchaseOrderApi.downloadPdf(order.id, order.po_id);
    } catch (downloadError) {
      toast.error(downloadError instanceof Error ? downloadError.message : "Unable to download PDF.");
    }
  }

  const rows = useMemo<DataTableRow[]>(
    () =>
      (order?.lines ?? []).map((line) => ({
        id: line.id,
        href: `/purchase-orders/${purchaseOrderId}`,
        cells: {
          line_total: formatMoney(line.line_total),
          product: { content: line.product_name, title: line.product_name },
          quantity_ordered: line.quantity_ordered,
          quantity_received: line.quantity_received,
          remaining: remainingQuantity(line),
          sku: line.sku,
          unit_cost: formatMoney(line.unit_cost),
        },
      })),
    [order, purchaseOrderId],
  );

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading purchase order details." title="Loading purchase order" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadOrder} title="Unable to load purchase order" />
      ) : order ? (
        <div className="space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Link
                className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-stone-950"
                href="/purchase-orders"
              >
                <ArrowLeft className="size-4" />
                Purchase Orders
              </Link>
              <div className="mt-3 flex flex-wrap items-center gap-3">
                <h1 className="text-2xl font-semibold tracking-normal text-stone-950">{order.po_id}</h1>
                <PurchaseOrderStatusBadge status={order.status} />
              </div>
              <p className="mt-1 text-sm text-muted-foreground">
                {order.vendor_name} · {order.order_date}
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              {canEdit ? (
                <Button onClick={openEditDrawer} type="button" variant="outline">
                  <Pencil className="size-4" />
                  Edit
                </Button>
              ) : null}
              {canReceive ? (
                <Button disabled={isReceiving} onClick={openReceiveDrawer} type="button">
                  <PackageCheck className="size-4" />
                  Receive Products
                </Button>
              ) : null}
              {canDownloadPdf ? (
                <Button onClick={downloadPdf} type="button" variant="outline">
                  <Download className="size-4" />
                  Download PDF
                </Button>
              ) : null}
              {order.status === "open" || order.status === "partially_received" ? (
                <Button onClick={closeOrder} type="button" variant="outline">
                  Close PO
                </Button>
              ) : null}
              {order.status === "open" ? (
                <Button onClick={cancelOrder} type="button" variant="outline">
                  <XCircle className="size-4" />
                  Cancel
                </Button>
              ) : null}
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-4">
            <Metric label="Total" value={formatMoney(order.total)} />
            <Metric label="Received Progress" value={order.received_progress} />
            <Metric label="Fulfillment" value={`${order.fulfillment_percent}%`} />
            <Metric label="Status" value={order.status.replace("_", " ")} />
          </div>

          <Card>
            <CardContent className="space-y-4 p-4">
              <div>
                <h2 className="text-sm font-semibold text-stone-950">Line Items</h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  Receiving updates Quantity Received and product inventory.
                </p>
              </div>
              <DataTable
                columns={[
                  { key: "sku", label: "SKU", className: "w-[130px]" },
                  { key: "product", label: "Product" },
                  { key: "quantity_ordered", label: "Ordered", className: "w-[110px]" },
                  { key: "quantity_received", label: "Received", className: "w-[110px]" },
                  { key: "remaining", label: "Remaining", className: "w-[110px]" },
                  { key: "unit_cost", label: "Unit Cost", className: "w-[120px]" },
                  { key: "line_total", label: "Line Total", className: "w-[120px]" },
                ]}
                emptyMessage="No lines."
                rows={rows}
              />
            </CardContent>
          </Card>

          <ReceivingHistory order={order} />

          {order.notes ? (
            <Card>
              <CardContent className="p-4">
                <h2 className="text-sm font-semibold text-stone-950">Notes</h2>
                <p className="mt-2 whitespace-pre-wrap text-sm leading-6 text-stone-700">{order.notes}</p>
              </CardContent>
            </Card>
          ) : null}
          {isReceiveDrawerOpen ? (
            <ReceiveProductsDrawer
              errors={receiveErrors}
              isReceiving={isReceiving}
              onChangeQuantity={(lineId, value) => {
                setReceiveValues({ ...receiveValues, [lineId]: value });
                if (Object.keys(receiveErrors).length > 0) {
                  setReceiveErrors({});
                }
              }}
              onChangeReceivedCost={(lineId, value) => {
                setReceiveCosts({ ...receiveCosts, [lineId]: value });
                if (Object.keys(receiveErrors).length > 0) {
                  setReceiveErrors({});
                }
              }}
              onChangeVendorInvoiceNumber={(value) => {
                setVendorInvoiceNumber(value);
                if (receiveErrors.vendor_invoice_number) {
                  setReceiveErrors({ ...receiveErrors, vendor_invoice_number: "" });
                }
              }}
              onClose={() => setIsReceiveDrawerOpen(false)}
              onSubmit={receiveProducts}
              order={order}
              receiveCosts={receiveCosts}
              receiveValues={receiveValues}
              vendorInvoiceNumber={vendorInvoiceNumber}
            />
          ) : null}
          {isEditDrawerOpen && editValues ? (
            <PurchaseOrderDrawer
              errors={editErrors}
              isSaving={isSavingEdit}
              onChange={(values) => {
                setEditValues(values);
                if (Object.keys(editErrors).length > 0) {
                  setEditErrors(validatePurchaseOrderForm(values));
                }
              }}
              onClose={() => setIsEditDrawerOpen(false)}
              onSubmit={saveEdit}
              poNumber={order.po_id}
              products={products}
              submitLabel="Save Changes"
              subtitle="Only Open purchase orders can be edited."
              title="Edit Purchase Order"
              values={editValues}
              vendors={vendors}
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
      <p className="mt-2 text-xl font-semibold text-stone-950 capitalize">{value}</p>
    </div>
  );
}

function ReceivingHistory({ order }: { order: PurchaseOrder }) {
  if (order.receiving_history.length === 0) {
    return null;
  }

  return (
    <Card>
      <CardContent className="space-y-4 p-4">
        <h2 className="text-sm font-semibold text-stone-950">Receiving History</h2>
        <div className="grid gap-3">
          {order.receiving_history.map((receipt) => (
            <div className="rounded-lg border border-stone-200 p-3" key={receipt.id}>
              <div className="flex flex-col gap-1 sm:flex-row sm:items-center sm:justify-between">
                <p className="text-sm font-medium text-stone-950">
                  Vendor Invoice Number {receipt.vendor_invoice_number}
                </p>
                <p className="text-xs text-muted-foreground">
                  {new Date(receipt.received_date).toLocaleString()}
                </p>
              </div>
              <div className="mt-3 grid gap-2">
                {receipt.lines.map((line) => (
                  <div
                    className="grid gap-2 text-sm sm:grid-cols-[110px_minmax(0,1fr)_90px_120px_120px]"
                    key={line.id}
                  >
                    <span className="text-muted-foreground">{line.sku}</span>
                    <span className="truncate text-stone-950">{line.product_name}</span>
                    <span className="font-medium text-stone-950">{line.quantity_received}</span>
                    <span className="text-stone-700">{formatMoney(line.received_unit_cost)}</span>
                    <span className="font-medium text-stone-950">{formatMoney(line.line_total)}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}

function ReceiveProductsDrawer({
  errors,
  isReceiving,
  onChangeReceivedCost,
  onChangeQuantity,
  onChangeVendorInvoiceNumber,
  onClose,
  onSubmit,
  order,
  receiveCosts,
  receiveValues,
  vendorInvoiceNumber,
}: {
  errors: Record<string, string>;
  isReceiving: boolean;
  onChangeReceivedCost: (lineId: string, value: string) => void;
  onChangeQuantity: (lineId: string, value: string) => void;
  onChangeVendorInvoiceNumber: (value: string) => void;
  onClose: () => void;
  onSubmit: () => void;
  order: PurchaseOrder;
  receiveCosts: Record<string, string>;
  receiveValues: Record<string, string>;
  vendorInvoiceNumber: string;
}) {
  const invoiceRef = useRef<HTMLInputElement | null>(null);
  const fieldRefs = useRef<Record<string, HTMLInputElement | null>>({});

  useEffect(() => {
    if (errors.vendor_invoice_number) {
      invoiceRef.current?.focus();
      return;
    }
    const firstErrorKey = Object.keys(errors).find((key) => fieldRefs.current[key]);
    if (firstErrorKey) {
      fieldRefs.current[firstErrorKey]?.focus();
    }
  }, [errors]);

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <div className="fixed inset-0 z-50 bg-stone-950/20">
      <div className="ml-auto flex h-full w-full max-w-5xl flex-col border-l border-stone-200 bg-white shadow-xl">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-stone-200 bg-white px-6 py-4">
          <div>
            <h2 className="text-lg font-semibold tracking-normal text-stone-950">Receive Products</h2>
            <p className="mt-1 text-sm text-muted-foreground">{order.po_id}</p>
          </div>
          <Button aria-label="Close drawer" onClick={onClose} size="icon" type="button" variant="ghost">
            <X className="size-4" />
          </Button>
        </div>

        <form className="flex min-h-0 flex-1 flex-col" noValidate onSubmit={submit}>
          <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5">
            <div className="grid gap-4">
              <TextField
                error={errors.vendor_invoice_number}
                label="Vendor Invoice Number"
                onChange={(event: ChangeEvent<HTMLInputElement>) =>
                  onChangeVendorInvoiceNumber(event.target.value)
                }
                ref={invoiceRef}
                required
                value={vendorInvoiceNumber}
              />
              {errors.quantity ? <p className="text-sm font-medium text-red-600">{errors.quantity}</p> : null}
              <div className="grid gap-3">
                {order.lines.map((line) => (
                  <div className="rounded-lg border border-stone-200 p-4" key={line.id}>
                    <div className="flex min-w-0 flex-col gap-1 border-b border-stone-100 pb-3 sm:flex-row sm:items-center sm:justify-between">
                      <p className="truncate text-sm font-semibold text-stone-950" title={line.product_name}>
                        {line.product_name}
                      </p>
                      <p className="shrink-0 text-xs font-medium text-muted-foreground">SKU {line.sku}</p>
                    </div>

                    <div className="mt-4 grid gap-3">
                      <div className="grid gap-3 sm:grid-cols-3">
                        <ReadOnlyReceivingField label="Ordered" value={line.quantity_ordered} />
                        <ReadOnlyReceivingField label="Already Received" value={line.quantity_received} />
                        <TextField
                          className="w-full box-border"
                          error={errors[line.id]}
                          label="Receiving Now"
                          max={remainingQuantity(line)}
                          min="0"
                          onChange={(event: ChangeEvent<HTMLInputElement>) =>
                            onChangeQuantity(line.id, event.target.value)
                          }
                          ref={(node) => {
                            fieldRefs.current[line.id] = node;
                          }}
                          step="0.01"
                          type="number"
                          value={receiveValues[line.id] ?? ""}
                        />
                      </div>

                      <div className="grid gap-3 sm:grid-cols-2">
                        <TextField
                          className="w-full box-border"
                          error={errors[`${line.id}.cost`]}
                          label="Received Unit Cost"
                          min="0"
                          onChange={(event: ChangeEvent<HTMLInputElement>) =>
                            onChangeReceivedCost(line.id, event.target.value)
                          }
                          ref={(node) => {
                            fieldRefs.current[`${line.id}.cost`] = node;
                          }}
                          required={Number(receiveValues[line.id] || 0) > 0}
                          step="0.01"
                          type="number"
                          value={receiveCosts[line.id] ?? ""}
                        />
                        <ReadOnlyReceivingField
                          label="Line Total"
                          value={formatMoney(
                            Number(receiveValues[line.id] || 0) * Number(receiveCosts[line.id] || 0),
                          )}
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="sticky bottom-0 flex justify-end gap-2 border-t border-stone-200 bg-white px-6 py-4">
            <Button disabled={isReceiving} onClick={onClose} type="button" variant="outline">
              Cancel
            </Button>
            <Button disabled={isReceiving} type="submit">
              {isReceiving ? "Receiving..." : "Confirm Receiving"}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}

function ReadOnlyReceivingField({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="grid gap-1.5 text-sm font-medium text-stone-800">
      <p>{label}</p>
      <div className="flex h-10 min-w-0 items-center rounded-md border border-input bg-stone-50 px-3">
        <p className="truncate text-sm font-normal text-stone-950" title={String(value)}>
          {value}
        </p>
      </div>
    </div>
  );
}
