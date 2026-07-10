import { atlasApi, atlasFetch, buildListQuery } from "@/lib/api-client";

export const productStatusOptions = ["active", "inactive"] as const;
export const unitTypeOptions = ["unit", "box", "master"] as const;

export type ProductStatus = (typeof productStatusOptions)[number];
export type UnitType = (typeof unitTypeOptions)[number];

export type Product = {
  barcode: string | null;
  boxes_per_master: number | null;
  brand: string | null;
  category: string | null;
  company_id: string;
  cost: number | string | null;
  created_at: string;
  description: string | null;
  id: string;
  name: string;
  product_id: string;
  product_number: number;
  selling_price: number | string | null;
  sku: string;
  status: ProductStatus;
  unit_type: UnitType;
  units_per_box: number | null;
  updated_at: string;
};

export type ProductFormValues = {
  barcode: string;
  boxes_per_master: string;
  brand: string;
  category: string;
  cost: string;
  description: string;
  name: string;
  selling_price: string;
  sku: string;
  status: ProductStatus;
  unit_type: UnitType;
  units_per_box: string;
};

export type ProductFormErrors = Partial<Record<keyof ProductFormValues, string>>;

export type ProductListParams = {
  brand?: string;
  category?: string;
  search?: string;
  status?: string;
  unit_type?: string;
};

export function emptyProductFormValues(): ProductFormValues {
  return {
    barcode: "",
    boxes_per_master: "",
    brand: "",
    category: "",
    cost: "",
    description: "",
    name: "",
    selling_price: "",
    sku: "",
    status: "active",
    unit_type: "box",
    units_per_box: "",
  };
}

export function formValuesFromProduct(product: Product): ProductFormValues {
  return {
    barcode: product.barcode ?? "",
    boxes_per_master: product.boxes_per_master?.toString() ?? "",
    brand: product.brand ?? "",
    category: product.category ?? "",
    cost: product.cost?.toString() ?? "",
    description: product.description ?? "",
    name: product.name,
    selling_price: product.selling_price?.toString() ?? "",
    sku: product.sku,
    status: product.status,
    unit_type: product.unit_type,
    units_per_box: product.units_per_box?.toString() ?? "",
  };
}

export function productPayload(values: ProductFormValues) {
  return {
    barcode: nullable(values.barcode),
    boxes_per_master:
      values.unit_type === "master" ? nullableInteger(values.boxes_per_master) : null,
    brand: nullable(values.brand),
    category: nullable(values.category),
    cost: nullableNumber(values.cost),
    description: nullable(values.description),
    name: values.name.trim(),
    selling_price: nullableNumber(values.selling_price),
    sku: values.sku.trim(),
    status: values.status,
    unit_type: values.unit_type,
    units_per_box:
      values.unit_type === "box" || values.unit_type === "master"
        ? nullableInteger(values.units_per_box)
        : null,
  };
}

export function validateProductForm(values: ProductFormValues): ProductFormErrors {
  const errors: ProductFormErrors = {};
  if (!values.sku.trim()) {
    errors.sku = "SKU is required.";
  }
  if (!values.name.trim()) {
    errors.name = "Product Name is required.";
  }
  if (!values.unit_type) {
    errors.unit_type = "Unit of Measure is required.";
  }
  if ((values.unit_type === "box" || values.unit_type === "master") && !values.units_per_box) {
    errors.units_per_box = "Units per Box is required.";
  }
  if (values.unit_type === "master" && !values.boxes_per_master) {
    errors.boxes_per_master = "Boxes per Master is required.";
  }
  return errors;
}

export const productApi = {
  create: (values: ProductFormValues) => atlasApi.create<Product, object>("products", productPayload(values)),
  detail: (id: string) => atlasApi.detail<Product>("products", id),
  list: (params: ProductListParams = {}) => {
    const query = buildListQuery({ ...params, page: 1, page_size: 100 });
    return atlasFetch<{ items: Product[]; page: number; page_size: number; total: number }>(
      `/api/products${query ? `?${query}` : ""}`,
    );
  },
  update: (id: string, values: ProductFormValues) =>
    atlasApi.patch<Product, object>("products", id, productPayload(values)),
};

export function formatUnitType(unitType: UnitType) {
  return unitType === "unit" ? "Unit" : unitType === "box" ? "Box" : "Master";
}

export function formatMoney(value: Product["cost"]) {
  if (value === null || value === undefined || value === "") {
    return "Not set";
  }
  const numericValue = Number(value);
  if (Number.isNaN(numericValue)) {
    return "Not set";
  }
  return new Intl.NumberFormat("en-US", {
    currency: "USD",
    style: "currency",
  }).format(numericValue);
}

function nullable(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}

function nullableNumber(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : Number(trimmed);
}

function nullableInteger(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : Number.parseInt(trimmed, 10);
}
