import { atlasApi, atlasFetch, buildListQuery } from "@/lib/api-client";

export const customerPaymentTermsOptions = [
  "Due on Receipt",
  "Net 15",
  "Net 30",
  "Net 45",
  "Net 60",
  "Net 90",
] as const;

export const customerStatusOptions = ["active", "inactive"] as const;

export type CustomerPaymentTerms = (typeof customerPaymentTermsOptions)[number];
export type CustomerStatus = (typeof customerStatusOptions)[number];

export type Customer = {
  billing_city: string | null;
  billing_country: string | null;
  billing_state: string | null;
  billing_street: string | null;
  billing_zip_code: string | null;
  company_id: string;
  contact_name: string | null;
  created_at: string;
  credit_limit: string | null;
  customer_id: string;
  customer_number: number;
  email: string | null;
  id: string;
  name: string;
  notes: string | null;
  payment_terms: CustomerPaymentTerms | null;
  phone: string | null;
  shipping_city: string | null;
  shipping_country: string | null;
  shipping_state: string | null;
  shipping_street: string | null;
  shipping_zip_code: string | null;
  status: CustomerStatus;
  tax_id: string | null;
  updated_at: string;
};

export type CustomerFormValues = {
  billing_city: string;
  billing_country: string;
  billing_state: string;
  billing_street: string;
  billing_zip_code: string;
  contact_name: string;
  credit_limit: string;
  email: string;
  name: string;
  notes: string;
  payment_terms: string;
  phone: string;
  shipping_city: string;
  shipping_country: string;
  shipping_state: string;
  shipping_street: string;
  shipping_zip_code: string;
  status: string;
  tax_id: string;
};

export type CustomerFormErrors = Partial<Record<keyof CustomerFormValues, string>>;

export type CustomerListParams = {
  payment_terms?: string;
  search?: string;
  status?: string;
};

export function emptyCustomerFormValues(): CustomerFormValues {
  return {
    billing_city: "",
    billing_country: "",
    billing_state: "",
    billing_street: "",
    billing_zip_code: "",
    contact_name: "",
    credit_limit: "",
    email: "",
    name: "",
    notes: "",
    payment_terms: "",
    phone: "",
    shipping_city: "",
    shipping_country: "",
    shipping_state: "",
    shipping_street: "",
    shipping_zip_code: "",
    status: "active",
    tax_id: "",
  };
}

export function formValuesFromCustomer(customer: Customer): CustomerFormValues {
  return {
    billing_city: customer.billing_city ?? "",
    billing_country: customer.billing_country ?? "",
    billing_state: customer.billing_state ?? "",
    billing_street: customer.billing_street ?? "",
    billing_zip_code: customer.billing_zip_code ?? "",
    contact_name: customer.contact_name ?? "",
    credit_limit: customer.credit_limit ?? "",
    email: customer.email ?? "",
    name: customer.name,
    notes: customer.notes ?? "",
    payment_terms: customer.payment_terms ?? "",
    phone: customer.phone ?? "",
    shipping_city: customer.shipping_city ?? "",
    shipping_country: customer.shipping_country ?? "",
    shipping_state: customer.shipping_state ?? "",
    shipping_street: customer.shipping_street ?? "",
    shipping_zip_code: customer.shipping_zip_code ?? "",
    status: customer.status,
    tax_id: customer.tax_id ?? "",
  };
}

export function customerPayload(values: CustomerFormValues) {
  return {
    billing_city: nullable(values.billing_city),
    billing_country: nullable(values.billing_country),
    billing_state: nullable(values.billing_state),
    billing_street: nullable(values.billing_street),
    billing_zip_code: nullable(values.billing_zip_code),
    contact_name: nullable(values.contact_name),
    credit_limit: nullableNumber(values.credit_limit),
    email: nullable(values.email),
    name: values.name.trim(),
    notes: nullable(values.notes),
    payment_terms: nullable(values.payment_terms),
    phone: nullable(values.phone),
    shipping_city: nullable(values.shipping_city),
    shipping_country: nullable(values.shipping_country),
    shipping_state: nullable(values.shipping_state),
    shipping_street: nullable(values.shipping_street),
    shipping_zip_code: nullable(values.shipping_zip_code),
    status: values.status,
    tax_id: nullable(values.tax_id),
  };
}

export function validateCustomerForm(values: CustomerFormValues): CustomerFormErrors {
  const errors: CustomerFormErrors = {};
  if (!values.name.trim()) {
    errors.name = "Customer Name is required.";
  }
  if (!values.status) {
    errors.status = "Status is required.";
  }
  return errors;
}

export const customerApi = {
  create: (values: CustomerFormValues) =>
    atlasApi.create<Customer, object>("customers", customerPayload(values)),
  detail: (id: string) => atlasApi.detail<Customer>("customers", id),
  list: (params: CustomerListParams = {}) => {
    const query = buildListQuery({ ...params, page: 1, page_size: 100 });
    return atlasFetch<{ items: Customer[]; page: number; page_size: number; total: number }>(
      `/api/customers${query ? `?${query}` : ""}`,
    );
  },
  update: (id: string, values: CustomerFormValues) =>
    atlasApi.patch<Customer, object>("customers", id, customerPayload(values)),
};

export function formatCustomerMoney(value: string | number | null) {
  if (value === null || value === "") return "Not set";
  const amount = Number(value);
  if (Number.isNaN(amount)) return "Not set";
  return new Intl.NumberFormat("en-US", { currency: "USD", style: "currency" }).format(amount);
}

function nullable(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}

function nullableNumber(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : Number(trimmed);
}
