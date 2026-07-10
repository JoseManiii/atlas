"use client";

import { useEffect, useMemo, useState } from "react";

import { AtlasEmptyState, AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { DataTable, type DataTableRow } from "@/components/data-table";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type InventoryListResponse,
  type InventoryRecord,
  formatInventoryDate,
  formatInventoryMoney,
  inventoryApi,
} from "./inventory-api";

export function InventoryPage() {
  const [records, setRecords] = useState<InventoryRecord[]>([]);
  const [summary, setSummary] = useState<InventoryListResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadInventory() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await inventoryApi.list();
      setRecords(response.items);
      setSummary(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load inventory.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadInventory();
  }, []);

  const sortedRecords = useMemo(
    () =>
      [...records].sort((left, right) =>
        left.sku.localeCompare(right.sku, undefined, { numeric: false }),
      ),
    [records],
  );

  const rows = useMemo<DataTableRow[]>(
    () =>
      sortedRecords.map((record) => ({
        id: record.id,
        href: `/inventory/${record.id}`,
        cells: {
          average_unit_cost: formatInventoryMoney(record.average_unit_cost),
          last_po: record.last_purchase_order_number ?? "Not set",
          last_received: formatInventoryDate(record.last_received_date),
          product: { content: record.product_name, title: record.product_name },
          quantity_on_hand: record.quantity_on_hand,
          sku: record.sku,
        },
      })),
    [sortedRecords],
  );

  return (
    <AtlasShell>
      <div className="space-y-5">
        <div>
          <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Inventory</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Read-only stock created by receiving Purchase Orders.
          </p>
        </div>

        <div className="grid gap-4 md:grid-cols-3">
          <Metric label="Total Products" value={String(summary?.total_products ?? 0)} />
          <Metric label="Total Units On Hand" value={summary?.total_units_on_hand ?? "0"} />
          <Metric
            label="Total Inventory Value"
            value={formatInventoryMoney(summary?.total_inventory_value ?? "0")}
          />
        </div>

        <Card>
          <CardContent className="p-4">
            {isLoading ? (
              <AtlasLoadingState body="Loading inventory records." title="Loading inventory" />
            ) : error ? (
              <AtlasErrorState body={error} onRetry={loadInventory} title="Unable to load inventory" />
            ) : records.length === 0 ? (
              <AtlasEmptyState
                body="Inventory will appear after products are received inside Purchase Orders."
                title="No inventory yet"
              />
            ) : (
              <DataTable
                columns={[
                  { key: "sku", label: "SKU", className: "w-[140px]" },
                  { key: "product", label: "Product" },
                  { key: "quantity_on_hand", label: "Quantity On Hand", className: "w-[170px]" },
                  { key: "average_unit_cost", label: "Average Unit Cost", className: "w-[170px]" },
                  { key: "last_received", label: "Last Received", className: "w-[150px]" },
                  { key: "last_po", label: "Last Purchase Order", className: "w-[170px]" },
                ]}
                emptyMessage="No inventory records."
                rows={rows}
              />
            )}
          </CardContent>
        </Card>
      </div>
    </AtlasShell>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-stone-200 bg-white p-4">
      <p className="text-xs font-medium uppercase tracking-normal text-muted-foreground">{label}</p>
      <p className="mt-2 text-xl font-semibold text-stone-950">{value}</p>
    </div>
  );
}
