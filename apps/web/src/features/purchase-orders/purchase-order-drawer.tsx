"use client";

import { Plus, Trash2, X } from "lucide-react";
import { forwardRef, useEffect, useId, useMemo, useRef, useState } from "react";
import type { ChangeEvent, FormEvent, KeyboardEvent } from "react";

import { ReadOnlyField, SelectField, TextAreaField, TextField } from "@/components/form-fields";
import { Button } from "@/components/ui/button";
import type { Product } from "@/features/products/product-api";
import { formatMoney, type UnitType } from "@/features/products/product-api";
import type { Vendor } from "@/features/vendors/vendor-api";

import type {
  PurchaseOrderFormErrors,
  PurchaseOrderFormLine,
  PurchaseOrderFormValues,
} from "./purchase-order-api";

type PurchaseOrderDrawerProps = {
  errors: PurchaseOrderFormErrors;
  isSaving: boolean;
  onChange: (values: PurchaseOrderFormValues) => void;
  onClose: () => void;
  onSubmit: () => void;
  poNumber?: string;
  products: Product[];
  submitLabel?: string;
  subtitle?: string;
  title?: string;
  values: PurchaseOrderFormValues;
  vendors: Vendor[];
};

export function PurchaseOrderDrawer({
  errors,
  isSaving,
  onChange,
  onClose,
  onSubmit,
  poNumber = "Auto-generated",
  products,
  submitLabel = "Save Purchase Order",
  subtitle = "PO Number will be assigned after save.",
  title = "New Purchase Order",
  values,
  vendors,
}: PurchaseOrderDrawerProps) {
  const fieldRefs = useRef<Record<string, HTMLElement | null>>({});

  useEffect(() => {
    const firstKey = Object.keys(errors)[0];
    if (firstKey) {
      fieldRefs.current[firstKey]?.focus();
    }
  }, [errors]);

  function update(field: keyof PurchaseOrderFormValues) {
    return (event: ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
      onChange({ ...values, [field]: event.target.value });
    };
  }

  function updateLine(index: number, field: keyof PurchaseOrderFormLine, value: string) {
    const nextLines = [...values.lines];
    const current = { ...nextLines[index], [field]: value };
    if (field === "product_id") {
      const product = products.find((item) => item.id === value);
      current.sku_query = product?.sku ?? "";
      current.unit_cost = product?.cost?.toString() ?? "";
    }
    nextLines[index] = current;
    onChange({ ...values, lines: nextLines });
  }

  function addLine() {
    onChange({
      ...values,
      lines: [...values.lines, { product_id: "", quantity_ordered: "", sku_query: "", unit_cost: "" }],
    });
  }

  function removeLine(index: number) {
    if (values.lines.length === 1) return;
    onChange({ ...values, lines: values.lines.filter((_, lineIndex) => lineIndex !== index) });
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <div className="fixed inset-0 z-50 bg-stone-950/20">
      <div className="ml-auto flex h-full w-full max-w-4xl flex-col border-l border-stone-200 bg-white shadow-xl">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-stone-200 bg-white px-6 py-4">
          <div>
            <h2 className="text-lg font-semibold tracking-normal text-stone-950">{title}</h2>
            <p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>
          </div>
          <Button aria-label="Close drawer" onClick={onClose} size="icon" type="button" variant="ghost">
            <X className="size-4" />
          </Button>
        </div>

        <form className="flex min-h-0 flex-1 flex-col" noValidate onSubmit={submit}>
          <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5">
            <div className="grid gap-6">
              <section className="grid gap-4">
                <h3 className="text-xs font-semibold uppercase tracking-normal text-muted-foreground">Header</h3>
                <div className="grid gap-4 sm:grid-cols-2">
                  <ReadOnlyField label="PO Number" value={poNumber} />
                  <SelectField
                    error={errors.vendor_id}
                    label="Vendor"
                    onChange={update("vendor_id")}
                    ref={(node) => {
                      fieldRefs.current.vendor_id = node;
                    }}
                    required
                    value={values.vendor_id}
                  >
                    <option value="">Select vendor</option>
                    {vendors.map((vendor) => (
                      <option key={vendor.id} value={vendor.id}>
                        {vendor.name}
                      </option>
                    ))}
                  </SelectField>
                  <TextField
                    error={errors.order_date}
                    label="Order Date"
                    onChange={update("order_date")}
                    ref={(node) => {
                      fieldRefs.current.order_date = node;
                    }}
                    required
                    type="date"
                    value={values.order_date}
                  />
                </div>
                <TextAreaField label="Notes" onChange={update("notes")} value={values.notes} />
              </section>

              <section className="grid gap-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-xs font-semibold uppercase tracking-normal text-muted-foreground">Lines</h3>
                  <Button onClick={addLine} size="sm" type="button" variant="outline">
                    <Plus className="size-4" />
                    Add Line
                  </Button>
                </div>
                <div className="grid gap-3">
                  {values.lines.map((line, index) => {
                    const product = products.find((item) => item.id === line.product_id);
                    return (
                      <div className="grid gap-3 rounded-lg border border-stone-200 bg-stone-50 p-3" key={index}>
                        <div className="grid gap-3 md:grid-cols-[minmax(220px,0.9fr)_minmax(0,1.1fr)]">
                          <SkuSearchField
                            error={errors[`lines.${index}.product_id`]}
                            line={line}
                            onProductSelect={(selectedProduct) =>
                              updateLine(index, "product_id", selectedProduct.id)
                            }
                            onQueryChange={(query) => {
                              const nextLines = [...values.lines];
                              nextLines[index] = {
                                ...nextLines[index],
                                product_id: "",
                                sku_query: query,
                                unit_cost: "",
                              };
                              onChange({ ...values, lines: nextLines });
                            }}
                            products={products}
                            ref={(node) => {
                              fieldRefs.current[`lines.${index}.product_id`] = node;
                            }}
                          />
                          <ReadOnlyField label="Product Name" value={product?.name ?? "Select product"} />
                        </div>
                        <div className="grid gap-3 md:grid-cols-[minmax(120px,0.8fr)_minmax(150px,1fr)_minmax(150px,1fr)_minmax(140px,1fr)_44px] md:items-end">
                          <ReadOnlyField label="Unit Type" value={formatUnitType(product?.unit_type)} />
                          <TextField
                            error={errors[`lines.${index}.quantity_ordered`]}
                            label="Quantity Ordered"
                            min="0"
                            onChange={(event) => updateLine(index, "quantity_ordered", event.target.value)}
                            ref={(node) => {
                              fieldRefs.current[`lines.${index}.quantity_ordered`] = node;
                            }}
                            required
                            step="0.01"
                            type="number"
                            value={line.quantity_ordered}
                          />
                          <TextField
                            error={errors[`lines.${index}.unit_cost`]}
                            label="Unit Cost"
                            min="0"
                            onChange={(event) => updateLine(index, "unit_cost", event.target.value)}
                            ref={(node) => {
                              fieldRefs.current[`lines.${index}.unit_cost`] = node;
                            }}
                            required
                            step="0.01"
                            type="number"
                            value={line.unit_cost}
                          />
                          <ReadOnlyField
                            label="Line Total"
                            value={formatMoney(
                              Number(line.quantity_ordered || 0) * Number(line.unit_cost || 0),
                            )}
                          />
                          <div className="flex items-end">
                            <Button
                              aria-label="Remove line"
                              disabled={values.lines.length === 1}
                              onClick={() => removeLine(index)}
                              size="icon"
                              type="button"
                              variant="ghost"
                            >
                              <Trash2 className="size-4" />
                            </Button>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </section>
            </div>
          </div>

          <div className="sticky bottom-0 flex justify-end gap-2 border-t border-stone-200 bg-white px-6 py-4">
            <Button disabled={isSaving} onClick={onClose} type="button" variant="outline">
              Cancel
            </Button>
            <Button disabled={isSaving} type="submit">
              {isSaving ? "Saving..." : submitLabel}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}

const MAX_SUGGESTIONS = 8;

type SkuSearchFieldProps = {
  error?: string;
  line: PurchaseOrderFormLine;
  onProductSelect: (product: Product) => void;
  onQueryChange: (query: string) => void;
  products: Product[];
};

const SkuSearchField = forwardRef<HTMLInputElement, SkuSearchFieldProps>(
  ({ error, line, onProductSelect, onQueryChange, products }, ref) => {
    const [isOpen, setIsOpen] = useState(false);
    const [highlightedIndex, setHighlightedIndex] = useState(0);
    const listboxId = useId();
    const selectedProduct = products.find((product) => product.id === line.product_id);
    const query = selectedProduct ? selectedProduct.sku : line.sku_query ?? "";
    const suggestions = useMemo(
      () => searchProducts(products, selectedProduct ? "" : query),
      [products, query, selectedProduct],
    );

    function selectProduct(product: Product) {
      onProductSelect(product);
      setIsOpen(false);
      setHighlightedIndex(0);
    }

    function handleChange(event: ChangeEvent<HTMLInputElement>) {
      onQueryChange(event.target.value);
      setIsOpen(true);
      setHighlightedIndex(0);
    }

    function handleKeyDown(event: KeyboardEvent<HTMLInputElement>) {
      if (event.key === "Escape") {
        setIsOpen(false);
        return;
      }
      if (!isOpen && (event.key === "ArrowDown" || event.key === "ArrowUp")) {
        setIsOpen(true);
        return;
      }
      if (event.key === "ArrowDown") {
        event.preventDefault();
        setHighlightedIndex((current) => Math.min(current + 1, suggestions.length - 1));
        return;
      }
      if (event.key === "ArrowUp") {
        event.preventDefault();
        setHighlightedIndex((current) => Math.max(current - 1, 0));
        return;
      }
      if (event.key === "Enter" && isOpen && suggestions[highlightedIndex]) {
        event.preventDefault();
        selectProduct(suggestions[highlightedIndex]);
      }
    }

    return (
      <label className="relative grid gap-1.5 text-sm font-medium text-stone-800">
        <span>
          SKU Search<span className="ml-0.5 text-red-600">*</span>
        </span>
        <input
          aria-autocomplete="list"
          aria-controls={listboxId}
          aria-expanded={isOpen}
          aria-haspopup="listbox"
          aria-invalid={Boolean(error)}
          autoComplete="off"
          className={[
            "h-10 rounded-md border bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20",
            error ? "border-red-500 focus:border-red-500 focus:ring-red-200" : "border-input",
          ].join(" ")}
          onBlur={() => {
            window.setTimeout(() => setIsOpen(false), 120);
          }}
          onChange={handleChange}
          onFocus={() => {
            if (!selectedProduct && query.trim()) setIsOpen(true);
          }}
          onKeyDown={handleKeyDown}
          placeholder="Type SKU, product name, or barcode"
          ref={ref}
          role="combobox"
          value={query}
        />
        {error ? <span className="text-xs font-medium text-red-600">{error}</span> : null}
        {isOpen && !selectedProduct && query.trim() ? (
          <div className="absolute left-0 right-0 top-[4.25rem] z-20 overflow-hidden rounded-md border border-stone-200 bg-white shadow-lg">
            {suggestions.length === 0 ? (
              <div className="px-3 py-2 text-sm font-normal text-muted-foreground">No products found.</div>
            ) : (
              <ul className="max-h-72 overflow-y-auto py-1" id={listboxId} role="listbox">
                {suggestions.map((product, index) => (
                  <li key={product.id} role="option" aria-selected={index === highlightedIndex}>
                    <button
                      className={[
                        "grid w-full gap-0.5 px-3 py-2 text-left text-sm font-normal",
                        index === highlightedIndex ? "bg-stone-100" : "hover:bg-stone-50",
                      ].join(" ")}
                      onMouseDown={(event) => {
                        event.preventDefault();
                        selectProduct(product);
                      }}
                      type="button"
                    >
                      <span className="truncate font-medium text-stone-950">
                        {product.sku} - {product.name} - {formatUnitType(product.unit_type)} -{" "}
                        {formatMoney(product.cost)}
                      </span>
                      {product.brand ? (
                        <span className="truncate text-xs text-muted-foreground">{product.brand}</span>
                      ) : null}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        ) : null}
      </label>
    );
  },
);

SkuSearchField.displayName = "SkuSearchField";

function searchProducts(products: Product[], query: string) {
  const normalizedQuery = normalizeSearch(query);
  if (!normalizedQuery) return [];

  return products
    .map((product) => ({ product, rank: productSearchRank(product, normalizedQuery) }))
    .filter(
      (result): result is { product: Product; rank: number } => result.rank !== null,
    )
    .sort((left, right) => {
      if (left.rank !== right.rank) return left.rank - right.rank;
      return left.product.sku.localeCompare(right.product.sku);
    })
    .slice(0, MAX_SUGGESTIONS)
    .map(({ product }) => product);
}

function productSearchRank(product: Product, normalizedQuery: string) {
  const sku = normalizeSearch(product.sku);
  const name = normalizeSearch(product.name);
  const barcode = normalizeSearch(product.barcode ?? "");
  if (sku === normalizedQuery) return 0;
  if (sku.startsWith(normalizedQuery)) return 1;
  if (sku.includes(normalizedQuery)) return 2;
  if (name.includes(normalizedQuery)) return 3;
  if (barcode.includes(normalizedQuery)) return 4;
  return null;
}

function normalizeSearch(value: string) {
  return value.trim().toLowerCase();
}

function formatUnitType(unitType?: UnitType) {
  if (!unitType) return "Select product";
  if (unitType === "master") return "Master";
  if (unitType === "box") return "Box";
  return "Unit";
}
