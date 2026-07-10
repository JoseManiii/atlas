"use client";

import { X } from "lucide-react";
import { useEffect, useRef } from "react";
import type { ChangeEvent, FormEvent } from "react";

import { ReadOnlyField, SelectField, TextAreaField, TextField } from "@/components/form-fields";
import { Button } from "@/components/ui/button";

import {
  type Product,
  type ProductFormErrors,
  type ProductFormValues,
  formatUnitType,
  productStatusOptions,
  unitTypeOptions,
} from "./product-api";

type ProductDrawerProps = {
  errors: ProductFormErrors;
  isSaving: boolean;
  mode: "create" | "edit";
  onChange: (values: ProductFormValues) => void;
  onClose: () => void;
  onSubmit: () => void;
  product?: Product;
  values: ProductFormValues;
};

const requiredFieldOrder: Array<keyof ProductFormValues> = [
  "sku",
  "name",
  "unit_type",
  "units_per_box",
  "boxes_per_master",
];

export function ProductDrawer({
  errors,
  isSaving,
  mode,
  onChange,
  onClose,
  onSubmit,
  product,
  values,
}: ProductDrawerProps) {
  const fieldRefs = useRef<Partial<Record<keyof ProductFormValues, HTMLElement | null>>>({});

  useEffect(() => {
    const firstInvalidField = requiredFieldOrder.find((field) => errors[field]);
    if (firstInvalidField) {
      fieldRefs.current[firstInvalidField]?.focus();
    }
  }, [errors]);

  function update(field: keyof ProductFormValues) {
    return (event: ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
      onChange({ ...values, [field]: event.target.value });
    };
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit();
  }

  const requiresUnitsPerBox = values.unit_type === "box" || values.unit_type === "master";
  const requiresBoxesPerMaster = values.unit_type === "master";

  return (
    <div className="fixed inset-0 z-50 bg-stone-950/20">
      <div className="ml-auto flex h-full w-full max-w-2xl flex-col border-l border-stone-200 bg-white shadow-xl">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-stone-200 bg-white px-6 py-4">
          <div>
            <h2 className="text-lg font-semibold tracking-normal text-stone-950">
              {mode === "create" ? "New Product" : "Edit Product"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {mode === "create"
                ? "Product ID will be assigned automatically."
                : `Product ID ${product?.product_id}`}
            </p>
          </div>
          <Button aria-label="Close drawer" onClick={onClose} size="icon" type="button" variant="ghost">
            <X className="size-4" />
          </Button>
        </div>

        <form className="flex min-h-0 flex-1 flex-col" noValidate onSubmit={submit}>
          <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5">
            <div className="grid gap-5">
              <section className="grid gap-4">
                <SectionTitle title="General" />
                <div className="grid gap-4 sm:grid-cols-2">
                  <ReadOnlyField label="Product ID" value={product?.product_id ?? "Auto-generated"} />
                  <TextField
                    error={errors.sku}
                    label="SKU"
                    onChange={update("sku")}
                    ref={(node) => {
                      fieldRefs.current.sku = node;
                    }}
                    required
                    value={values.sku}
                  />
                  <TextField
                    error={errors.name}
                    label="Product Name"
                    onChange={update("name")}
                    ref={(node) => {
                      fieldRefs.current.name = node;
                    }}
                    required
                    value={values.name}
                  />
                  <SelectField label="Status" onChange={update("status")} required value={values.status}>
                    {productStatusOptions.map((status) => (
                      <option key={status} value={status}>
                        {status === "active" ? "Active" : "Inactive"}
                      </option>
                    ))}
                  </SelectField>
                </div>
                <TextAreaField label="Description" onChange={update("description")} value={values.description} />
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Classification" />
                <div className="grid gap-4 sm:grid-cols-2">
                  <TextField label="Brand" onChange={update("brand")} value={values.brand} />
                  <TextField label="Category" onChange={update("category")} value={values.category} />
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Unit of Measure" />
                <div className="grid gap-4 sm:grid-cols-2">
                  <SelectField
                    error={errors.unit_type}
                    label="Unit Type"
                    onChange={update("unit_type")}
                    ref={(node) => {
                      fieldRefs.current.unit_type = node;
                    }}
                    required
                    value={values.unit_type}
                  >
                    {unitTypeOptions.map((unitType) => (
                      <option key={unitType} value={unitType}>
                        {formatUnitType(unitType)}
                      </option>
                    ))}
                  </SelectField>
                  {requiresUnitsPerBox ? (
                    <TextField
                      error={errors.units_per_box}
                      label="Units per Box"
                      min="1"
                      onChange={update("units_per_box")}
                      ref={(node) => {
                        fieldRefs.current.units_per_box = node;
                      }}
                      required
                      type="number"
                      value={values.units_per_box}
                    />
                  ) : null}
                  {requiresBoxesPerMaster ? (
                    <TextField
                      error={errors.boxes_per_master}
                      label="Boxes per Master"
                      min="1"
                      onChange={update("boxes_per_master")}
                      ref={(node) => {
                        fieldRefs.current.boxes_per_master = node;
                      }}
                      required
                      type="number"
                      value={values.boxes_per_master}
                    />
                  ) : null}
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Pricing" />
                <div className="grid gap-4 sm:grid-cols-2">
                  <TextField label="Cost" min="0" onChange={update("cost")} step="0.01" type="number" value={values.cost} />
                  <TextField
                    label="Selling Price"
                    min="0"
                    onChange={update("selling_price")}
                    step="0.01"
                    type="number"
                    value={values.selling_price}
                  />
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Barcode" />
                <TextField label="Barcode" onChange={update("barcode")} value={values.barcode} />
              </section>
            </div>
          </div>

          <div className="sticky bottom-0 flex justify-end gap-2 border-t border-stone-200 bg-white px-6 py-4">
            <Button disabled={isSaving} onClick={onClose} type="button" variant="outline">
              Cancel
            </Button>
            <Button disabled={isSaving} type="submit">
              {isSaving ? "Saving..." : "Save Product"}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}

function SectionTitle({ title }: { title: string }) {
  return <h3 className="text-xs font-semibold uppercase tracking-normal text-muted-foreground">{title}</h3>;
}
