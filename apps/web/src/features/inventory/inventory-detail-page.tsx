"use client";

import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";

import { AtlasEmptyState, AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { DataTable, type DataTableRow } from "@/components/data-table";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type InventoryDetail,
  formatInventoryDate,
  formatInventoryMoney,
  formatMovementType,
  inventoryApi,
} from "./inventory-api";

export function InventoryDetailPage({ inventoryId }: { inventoryId: string }) {
  const [record, setRecord] = useState<InventoryDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadInventory() {
    setIsLoading(true);
    setError(null);
    try {
      setRecord(await inventoryApi.detail(inventoryId));
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load inventory.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadInventory();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [inventoryId]);

  const rows = useMemo<DataTableRow[]>(
    () =>
      (record?.movements ?? []).map((movement) => ({
        id: movement.id,
        href: `/inventory/${inventoryId}`,
        cells: {
          date: formatInventoryDate(movement.occurred_at),
          quantity_change: movement.quantity_change,
          received_unit_cost: formatInventoryMoney(movement.received_unit_cost),
          reference: movement.reference,
          type: formatMovementType(movement.movement_type),
          vendor_invoice_number: movement.vendor_invoice_number,
        },
      })),
    [inventoryId, record],
  );

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading inventory details." title="Loading inventory" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadInventory} title="Unable to load inventory" />
      ) : record ? (
        <div className="space-y-5">
          <div>
            <Link
              className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-stone-950"
              href="/inventory"
            >
              <ArrowLeft className="size-4" />
              Inventory
            </Link>
            <h1 className="mt-3 text-2xl font-semibold tracking-normal text-stone-950">
              {record.product_name}
            </h1>
            <p className="mt-1 text-sm text-muted-foreground">SKU {record.sku}</p>
          </div>

          <div className="grid gap-4 md:grid-cols-3 xl:grid-cols-5">
            <Metric label="Quantity On Hand" value={record.quantity_on_hand} />
            <Metric label="Average Unit Cost" value={formatInventoryMoney(record.average_unit_cost)} />
            <Metric label="Inventory Value" value={formatInventoryMoney(record.inventory_value)} />
            <Metric label="Last Received" value={formatInventoryDate(record.last_received_date)} />
            <Metric label="Last Purchase Order" value={record.last_purchase_order_number ?? "Not set"} />
          </div>

          <Card>
            <CardContent className="space-y-4 p-4">
              <div>
                <h2 className="text-sm font-semibold text-stone-950">Movement History</h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  Purchase Order receipts that changed this product inventory.
                </p>
              </div>
              {record.movements.length === 0 ? (
                <AtlasEmptyState
                  body="Movement history will appear when Purchase Orders are received."
                  title="No movements yet"
                />
              ) : (
                <DataTable
                  columns={[
                    { key: "date", label: "Date", className: "w-[180px]" },
                    { key: "type", label: "Type", className: "w-[130px]" },
                    { key: "reference", label: "Reference", className: "w-[140px]" },
                    {
                      key: "vendor_invoice_number",
                      label: "Vendor Invoice Number",
                      className: "w-[190px]",
                    },
                    { key: "quantity_change", label: "Quantity Change", className: "w-[150px]" },
                    { key: "received_unit_cost", label: "Received Unit Cost", className: "w-[170px]" },
                  ]}
                  emptyMessage="No movements."
                  rows={rows}
                />
              )}
            </CardContent>
          </Card>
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
