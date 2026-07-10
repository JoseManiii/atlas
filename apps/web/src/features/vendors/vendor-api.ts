import { atlasApi, atlasFetch, buildListQuery } from "@/lib/api-client";

export const paymentTermsOptions = [
  "Due on Receipt",
  "Net 15",
  "Net 30",
  "Net 45",
  "Net 60",
  "Net 90",
] as const;

export const vendorStatusOptions = ["active", "inactive"] as const;

export type PaymentTerms = (typeof paymentTermsOptions)[number];
export type VendorStatus = (typeof vendorStatusOptions)[number];

export type Vendor = {
  city: string | null;
  company_id: string;
  contact_name: string | null;
  country: string | null;
  created_at: string;
  email: string | null;
  id: string;
  name: string;
  notes: string | null;
  payment_terms: PaymentTerms | null;
  phone: string | null;
  state: string | null;
  status: VendorStatus;
  street: string | null;
  tax_id: string | null;
  updated_at: string;
  vendor_id: string;
  vendor_number: number;
  zip_code: string | null;
};

export type VendorFormValues = {
  city: string;
  contact_name: string;
  country: string;
  email: string;
  name: string;
  notes: string;
  payment_terms: string;
  phone: string;
  state: string;
  status: VendorStatus;
  street: string;
  tax_id: string;
  zip_code: string;
};

export type VendorFormErrors = Partial<Record<keyof VendorFormValues, string>>;

export type VendorListParams = {
  payment_terms?: string;
  search?: string;
  status?: string;
};

export function emptyVendorFormValues(): VendorFormValues {
  return {
    city: "",
    contact_name: "",
    country: "",
    email: "",
    name: "",
    notes: "",
    payment_terms: "",
    phone: "",
    state: "",
    status: "active",
    street: "",
    tax_id: "",
    zip_code: "",
  };
}

export function formValuesFromVendor(vendor: Vendor): VendorFormValues {
  return {
    city: vendor.city ?? "",
    contact_name: vendor.contact_name ?? "",
    country: vendor.country ?? "",
    email: vendor.email ?? "",
    name: vendor.name,
    notes: vendor.notes ?? "",
    payment_terms: vendor.payment_terms ?? "",
    phone: vendor.phone ?? "",
    state: vendor.state ?? "",
    status: vendor.status,
    street: vendor.street ?? "",
    tax_id: vendor.tax_id ?? "",
    zip_code: vendor.zip_code ?? "",
  };
}

export function vendorPayload(values: VendorFormValues) {
  return {
    city: nullable(values.city),
    contact_name: nullable(values.contact_name),
    country: nullable(values.country),
    email: nullable(values.email),
    name: values.name.trim(),
    notes: nullable(values.notes),
    payment_terms: nullable(values.payment_terms),
    phone: nullable(values.phone),
    state: nullable(values.state),
    status: values.status,
    street: nullable(values.street),
    tax_id: nullable(values.tax_id),
    zip_code: nullable(values.zip_code),
  };
}

export function validateVendorForm(values: VendorFormValues): VendorFormErrors {
  const errors: VendorFormErrors = {};
  if (!values.name.trim()) {
    errors.name = "Vendor Name is required.";
  }
  return errors;
}

export const vendorApi = {
  create: (values: VendorFormValues) => atlasApi.create<Vendor, object>("vendors", vendorPayload(values)),
  detail: (id: string) => atlasApi.detail<Vendor>("vendors", id),
  list: (params: VendorListParams = {}) => {
    const query = buildListQuery({ ...params, page: 1, page_size: 100 });
    return atlasFetch<{ items: Vendor[]; page: number; page_size: number; total: number }>(
      `/api/vendors${query ? `?${query}` : ""}`,
    );
  },
  update: (id: string, values: VendorFormValues) =>
    atlasApi.patch<Vendor, object>("vendors", id, vendorPayload(values)),
};

function nullable(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}
