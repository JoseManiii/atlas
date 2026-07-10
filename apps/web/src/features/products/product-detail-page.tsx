"use client";

import { ArrowLeft, Pencil } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { useAtlasToast } from "@/components/toast-provider";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type Product,
  type ProductFormErrors,
  type ProductFormValues,
  formValuesFromProduct,
  formatMoney,
  formatUnitType,
  productApi,
  validateProductForm,
} from "./product-api";
import { ProductDrawer } from "./product-drawer";
import { ProductStatusBadge } from "./products-page";

export function ProductDetailPage({ productId }: { productId: string }) {
  const toast = useAtlasToast();
  const [product, setProduct] = useState<Product | null>(null);
  const [formValues, setFormValues] = useState<ProductFormValues | null>(null);
  const [formErrors, setFormErrors] = useState<ProductFormErrors>({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  async function loadProduct() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await productApi.detail(productId);
      setProduct(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load product.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadProduct();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [productId]);

  function openEditDrawer() {
    if (!product) return;
    setFormValues(formValuesFromProduct(product));
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function saveProduct() {
    if (!formValues || !product) return;
    const errors = validateProductForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsSaving(true);
    try {
      const updated = await productApi.update(product.id, formValues);
      setProduct(updated);
      toast.success("Product updated.");
      setIsDrawerOpen(false);
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to update product.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading product details." title="Loading product" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadProduct} title="Unable to load product" />
      ) : product ? (
        <div className="space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Link
                className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-stone-950"
                href="/products"
              >
                <ArrowLeft className="size-4" />
                Products
              </Link>
              <div className="mt-3 flex flex-wrap items-center gap-3">
                <h1 className="text-2xl font-semibold tracking-normal text-stone-950">{product.name}</h1>
                <ProductStatusBadge status={product.status} />
              </div>
              <p className="mt-1 text-sm text-muted-foreground">
                Product ID {product.product_id} · SKU {product.sku}
              </p>
            </div>
            <Button onClick={openEditDrawer} type="button">
              <Pencil className="size-4" />
              Edit
            </Button>
          </div>

          <Card>
            <CardContent className="space-y-6 p-5">
              <DetailSection
                items={[
                  ["Product ID", product.product_id],
                  ["SKU", product.sku],
                  ["Product Name", product.name],
                  ["Status", product.status === "active" ? "Active" : "Inactive"],
                  ["Description", product.description],
                ]}
                title="General"
              />
              <DetailSection
                items={[
                  ["Brand", product.brand],
                  ["Category", product.category],
                ]}
                title="Classification"
              />
              <DetailSection
                items={[
                  ["Unit Type", formatUnitType(product.unit_type)],
                  ["Units per Box", product.units_per_box?.toString() ?? null],
                  ["Boxes per Master", product.boxes_per_master?.toString() ?? null],
                ]}
                title="Unit of Measure"
              />
              <DetailSection
                items={[
                  ["Cost", formatMoney(product.cost)],
                  ["Selling Price", formatMoney(product.selling_price)],
                  ["Barcode", product.barcode],
                ]}
                title="Pricing and Barcode"
              />
            </CardContent>
          </Card>
        </div>
      ) : null}

      {isDrawerOpen && product && formValues ? (
        <ProductDrawer
          errors={formErrors}
          isSaving={isSaving}
          mode="edit"
          onChange={(values) => {
            setFormValues(values);
            if (Object.keys(formErrors).length > 0) {
              setFormErrors(validateProductForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={saveProduct}
          product={product}
          values={formValues}
        />
      ) : null}
    </AtlasShell>
  );
}

function DetailSection({
  items,
  title,
}: {
  items: Array<[string, string | null]>;
  title: string;
}) {
  return (
    <section>
      <h2 className="text-sm font-semibold text-stone-950">{title}</h2>
      <dl className="mt-3 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {items.map(([label, value]) => (
          <div className="rounded-md border border-stone-200 bg-stone-50 px-3 py-2" key={label}>
            <dt className="text-xs text-muted-foreground">{label}</dt>
            <dd className="mt-1 truncate text-sm font-medium text-stone-950" title={value ?? "Not set"}>
              {value || "Not set"}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
