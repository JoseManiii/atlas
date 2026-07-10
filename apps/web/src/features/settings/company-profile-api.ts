import { atlasFetch } from "@/lib/api-client";

export type CompanyProfile = {
  company_id: string;
  company_name: string;
  created_at: string;
  email: string | null;
  id: string;
  legal_name: string | null;
  phone: string | null;
  physical_city: string | null;
  physical_country: string | null;
  physical_state: string | null;
  physical_street_address: string | null;
  physical_zip_code: string | null;
  postal_city: string | null;
  postal_country: string | null;
  postal_state: string | null;
  postal_street_address: string | null;
  postal_zip_code: string | null;
  tax_id: string | null;
  updated_at: string;
  website: string | null;
};

export type CompanyProfileFormValues = {
  company_name: string;
  email: string;
  legal_name: string;
  phone: string;
  physical_city: string;
  physical_country: string;
  physical_state: string;
  physical_street_address: string;
  physical_zip_code: string;
  postal_city: string;
  postal_country: string;
  postal_state: string;
  postal_street_address: string;
  postal_zip_code: string;
  tax_id: string;
  website: string;
};

export type CompanyProfileFormErrors = Partial<Record<keyof CompanyProfileFormValues, string>>;

export function formValuesFromCompanyProfile(profile: CompanyProfile): CompanyProfileFormValues {
  return {
    company_name: profile.company_name,
    email: profile.email ?? "",
    legal_name: profile.legal_name ?? "",
    phone: profile.phone ?? "",
    physical_city: profile.physical_city ?? "",
    physical_country: profile.physical_country ?? "",
    physical_state: profile.physical_state ?? "",
    physical_street_address: profile.physical_street_address ?? "",
    physical_zip_code: profile.physical_zip_code ?? "",
    postal_city: profile.postal_city ?? "",
    postal_country: profile.postal_country ?? "",
    postal_state: profile.postal_state ?? "",
    postal_street_address: profile.postal_street_address ?? "",
    postal_zip_code: profile.postal_zip_code ?? "",
    tax_id: profile.tax_id ?? "",
    website: profile.website ?? "",
  };
}

export function validateCompanyProfileForm(
  values: CompanyProfileFormValues,
): CompanyProfileFormErrors {
  const errors: CompanyProfileFormErrors = {};
  if (!values.company_name.trim()) {
    errors.company_name = "Company Name is required.";
  }
  return errors;
}

export function companyProfilePayload(values: CompanyProfileFormValues) {
  return {
    company_name: values.company_name.trim(),
    email: nullable(values.email),
    legal_name: nullable(values.legal_name),
    phone: nullable(values.phone),
    physical_city: nullable(values.physical_city),
    physical_country: nullable(values.physical_country),
    physical_state: nullable(values.physical_state),
    physical_street_address: nullable(values.physical_street_address),
    physical_zip_code: nullable(values.physical_zip_code),
    postal_city: nullable(values.postal_city),
    postal_country: nullable(values.postal_country),
    postal_state: nullable(values.postal_state),
    postal_street_address: nullable(values.postal_street_address),
    postal_zip_code: nullable(values.postal_zip_code),
    tax_id: nullable(values.tax_id),
    website: nullable(values.website),
  };
}

export const companyProfileApi = {
  get: () => atlasFetch<CompanyProfile>("/api/settings/company-profile"),
  update: (values: CompanyProfileFormValues) =>
    atlasFetch<CompanyProfile>("/api/settings/company-profile", {
      body: JSON.stringify(companyProfilePayload(values)),
      method: "PATCH",
    }),
};

function nullable(value: string) {
  const trimmed = value.trim();
  return trimmed === "" ? null : trimmed;
}
