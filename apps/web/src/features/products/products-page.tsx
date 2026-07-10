"use client";

import { Plus } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { AtlasEmptyState, AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { DataTable, type DataTableRow } from "@/components/data-table";
import { useAtlasToast } from "@/components/toast-provider";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type Product,
  type ProductFormErrors,
  type ProductFormValues,
  emptyProductFormValues,
  formatMoney,
  formatUnitType,
  productApi,
  unitTypeOptions,
  validateProductForm,
} from "./product-api";
import { ProductDrawer } from "./product-drawer";

export function ProductsPage() {
  const toast = useAtlasToast();
  const [products, setProducts] = useState<Product[]>([]);
  const [search, setSearch] = useState("");
  const [brand, setBrand] = useState("");
  const [category, setCategory] = useState("");
  const [status, setStatus] = useState("");
  const [unitType, setUnitType] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [formValues, setFormValues] = useState<ProductFormValues>(emptyProductFormValues);
  const [formErrors, setFormErrors] = useState<ProductFormErrors>({});

  async function loadProducts() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await productApi.list({
        brand,
        category,
        search,
        status,
        unit_type: unitType,
      });
      setProducts(response.items);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load products.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadProducts();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [brand, category, search, status, unitType]);

  function openCreateDrawer() {
    setFormValues(emptyProductFormValues());
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function saveProduct() {
    const errors = validateProductForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsSaving(true);
    try {
      await productApi.create(formValues);
      toast.success("Product created.");
      setIsDrawerOpen(false);
      await loadProducts();
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to save product.");
    } finally {
      setIsSaving(false);
    }
  }

  const sortedProducts = useMemo(
    () =>
      [...products].sort((left, right) =>
        left.sku.localeCompare(right.sku, undefined, { numeric: false }),
      ),
    [products],
  );

  const rows = useMemo<DataTableRow[]>(
    () =>
      sortedProducts.map((product) => ({
        id: product.id,
        href: `/products/${product.id}`,
        cells: {
          brand: product.brand ?? "Not set",
          category: product.category ?? "Not set",
          cost: formatMoney(product.cost),
          name: { content: product.name, title: product.name },
          price: formatMoney(product.selling_price),
          sku: { content: product.sku, title: product.sku },
          status: <ProductStatusBadge status={product.status} />,
          unit_type: formatUnitType(product.unit_type),
        },
      })),
    [sortedProducts],
  );

  return (
    <AtlasShell>
      <div className="space-y-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Products</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Product master records for items Magic Supplies buys and sells.
            </p>
          </div>
          <Button onClick={openCreateDrawer} type="button">
            <Plus className="size-4" />
            New Product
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
                  placeholder="Product ID, SKU, name, or barcode"
                  value={search}
                />
              </label>
              <div className="grid min-w-0 grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
                <FilterInput label="Brand" onChange={setBrand} value={brand} />
                <FilterInput label="Category" onChange={setCategory} value={category} />
                <label className="grid min-w-0 gap-1.5 text-sm font-medium text-stone-800">
                  Status
                  <select
                    className="h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                    onChange={(event) => setStatus(event.target.value)}
                    value={status}
                  >
                    <option value="">All statuses</option>
                    <option value="active">Active</option>
                    <option value="inactive">Inactive</option>
                  </select>
                </label>
                <label className="grid min-w-0 gap-1.5 text-sm font-medium text-stone-800">
                  Unit Type
                  <select
                    className="h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                    onChange={(event) => setUnitType(event.target.value)}
                    value={unitType}
                  >
                    <option value="">All units</option>
                    {unitTypeOptions.map((option) => (
                      <option key={option} value={option}>
                        {formatUnitType(option)}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
            </div>

            {isLoading ? (
              <AtlasLoadingState body="Loading product records." title="Loading products" />
            ) : error ? (
              <AtlasErrorState body={error} onRetry={loadProducts} title="Unable to load products" />
            ) : products.length === 0 ? (
              <AtlasEmptyState
                action={
                  <Button onClick={openCreateDrawer} type="button">
                    <Plus className="size-4" />
                    New Product
                  </Button>
                }
                body="Create the first product master record when you are ready."
                title="No products yet"
              />
            ) : (
              <DataTable
                columns={[
                  { key: "sku", label: "SKU", className: "w-[130px]" },
                  { key: "name", label: "Product Name" },
                  { key: "brand", label: "Brand", className: "w-[120px]" },
                  { key: "category", label: "Category", className: "w-[120px]" },
                  { key: "unit_type", label: "Unit Type", className: "w-[110px]" },
                  { key: "cost", label: "Cost", className: "w-[105px]" },
                  { key: "price", label: "Price", className: "w-[105px]" },
                  { key: "status", label: "Status", className: "w-[110px]" },
                ]}
                emptyMessage="No products match these filters."
                rows={rows}
              />
            )}
          </CardContent>
        </Card>
      </div>

      {isDrawerOpen ? (
        <ProductDrawer
          errors={formErrors}
          isSaving={isSaving}
          mode="create"
          onChange={(values) => {
            setFormValues(values);
            if (Object.keys(formErrors).length > 0) {
              setFormErrors(validateProductForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={saveProduct}
          values={formValues}
        />
      ) : null}
    </AtlasShell>
  );
}

export function ProductStatusBadge({ status }: { status: Product["status"] }) {
  return (
    <Badge tone={status === "active" ? "green" : "neutral"}>
      {status === "active" ? "Active" : "Inactive"}
    </Badge>
  );
}

function FilterInput({
  label,
  onChange,
  value,
}: {
  label: string;
  onChange: (value: string) => void;
  value: string;
}) {
  return (
    <label className="grid min-w-0 gap-1.5 text-sm font-medium text-stone-800">
      {label}
      <input
        className="h-10 min-w-0 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
        onChange={(event) => onChange(event.target.value)}
        value={value}
      />
    </label>
  );
}
