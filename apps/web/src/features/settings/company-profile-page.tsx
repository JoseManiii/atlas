"use client";

import { Save } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import type { ChangeEvent } from "react";

import { AtlasErrorState, AtlasLoadingState } from "@/components/async-state";
import { TextField } from "@/components/form-fields";
import { useAtlasToast } from "@/components/toast-provider";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { AtlasShell } from "@/layouts/atlas-shell";

import {
  type CompanyProfile,
  type CompanyProfileFormErrors,
  type CompanyProfileFormValues,
  companyProfileApi,
  formValuesFromCompanyProfile,
  validateCompanyProfileForm,
} from "./company-profile-api";

export function CompanyProfilePage() {
  const toast = useAtlasToast();
  const companyNameRef = useRef<HTMLInputElement | null>(null);
  const [profile, setProfile] = useState<CompanyProfile | null>(null);
  const [values, setValues] = useState<CompanyProfileFormValues | null>(null);
  const [errors, setErrors] = useState<CompanyProfileFormErrors>({});
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadProfile() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await companyProfileApi.get();
      setProfile(response);
      setValues(formValuesFromCompanyProfile(response));
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load company profile.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadProfile();
  }, []);

  async function saveProfile() {
    if (!values) return;
    const nextErrors = validateCompanyProfileForm(values);
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) {
      companyNameRef.current?.focus();
      return;
    }

    setIsSaving(true);
    try {
      const updated = await companyProfileApi.update(values);
      setProfile(updated);
      setValues(formValuesFromCompanyProfile(updated));
      toast.success("Company profile saved.");
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to save company profile.");
    } finally {
      setIsSaving(false);
    }
  }

  function updateField(field: keyof CompanyProfileFormValues, value: string) {
    if (!values) return;
    const nextValues = { ...values, [field]: value };
    setValues(nextValues);
    if (Object.keys(errors).length > 0) {
      setErrors(validateCompanyProfileForm(nextValues));
    }
  }

  return (
    <AtlasShell>
      <div className="space-y-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Company Profile</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Company information used on generated documents.
            </p>
          </div>
          <Button disabled={isSaving || !values} onClick={saveProfile} type="button">
            <Save className="size-4" />
            {isSaving ? "Saving..." : "Save Changes"}
          </Button>
        </div>

        <Card>
          <CardContent className="p-5">
            {isLoading ? (
              <AtlasLoadingState body="Loading company profile." title="Loading profile" />
            ) : error ? (
              <AtlasErrorState body={error} onRetry={loadProfile} title="Unable to load profile" />
            ) : values ? (
              <div className="grid gap-6">
                <section>
                  <h2 className="text-sm font-semibold text-stone-950">General Information</h2>
                  <div className="mt-3 grid gap-4 md:grid-cols-2">
                    <TextField
                      error={errors.company_name}
                      label="Company Name"
                      onChange={(event: ChangeEvent<HTMLInputElement>) =>
                        updateField("company_name", event.target.value)
                      }
                      ref={companyNameRef}
                      required
                      value={values.company_name}
                    />
                    <ProfileField
                      label="Legal Name"
                      onChange={(value) => updateField("legal_name", value)}
                      value={values.legal_name}
                    />
                    <ProfileField
                      label="Phone"
                      onChange={(value) => updateField("phone", value)}
                      value={values.phone}
                    />
                    <ProfileField
                      label="Email"
                      onChange={(value) => updateField("email", value)}
                      value={values.email}
                    />
                    <ProfileField
                      label="Website"
                      onChange={(value) => updateField("website", value)}
                      value={values.website}
                    />
                    <ProfileField
                      label="Tax ID"
                      onChange={(value) => updateField("tax_id", value)}
                      value={values.tax_id}
                    />
                  </div>
                </section>

                <section>
                  <h2 className="text-sm font-semibold text-stone-950">Physical Address</h2>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Used for Ship To and receiving location on generated documents.
                  </p>
                  <div className="mt-3 grid gap-4 md:grid-cols-2">
                    <ProfileField
                      label="Physical Street Address"
                      onChange={(value) => updateField("physical_street_address", value)}
                      value={values.physical_street_address}
                    />
                    <ProfileField
                      label="Physical City"
                      onChange={(value) => updateField("physical_city", value)}
                      value={values.physical_city}
                    />
                    <ProfileField
                      label="Physical State"
                      onChange={(value) => updateField("physical_state", value)}
                      value={values.physical_state}
                    />
                    <ProfileField
                      label="Physical ZIP Code"
                      onChange={(value) => updateField("physical_zip_code", value)}
                      value={values.physical_zip_code}
                    />
                    <ProfileField
                      label="Physical Country"
                      onChange={(value) => updateField("physical_country", value)}
                      value={values.physical_country}
                    />
                  </div>
                </section>

                <section>
                  <h2 className="text-sm font-semibold text-stone-950">Postal Address</h2>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Used for Bill To, mailing address, and business correspondence.
                  </p>
                  <div className="mt-3 grid gap-4 md:grid-cols-2">
                    <ProfileField
                      label="Postal Street Address"
                      onChange={(value) => updateField("postal_street_address", value)}
                      value={values.postal_street_address}
                    />
                    <ProfileField
                      label="Postal City"
                      onChange={(value) => updateField("postal_city", value)}
                      value={values.postal_city}
                    />
                    <ProfileField
                      label="Postal State"
                      onChange={(value) => updateField("postal_state", value)}
                      value={values.postal_state}
                    />
                    <ProfileField
                      label="Postal ZIP Code"
                      onChange={(value) => updateField("postal_zip_code", value)}
                      value={values.postal_zip_code}
                    />
                    <ProfileField
                      label="Postal Country"
                      onChange={(value) => updateField("postal_country", value)}
                      value={values.postal_country}
                    />
                  </div>
                </section>

                <section className="rounded-lg border border-dashed border-stone-200 bg-stone-50 p-4">
                  <h2 className="text-sm font-semibold text-stone-950">Logo</h2>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Logo support will be added after document file handling is ready.
                  </p>
                </section>
              </div>
            ) : null}
          </CardContent>
        </Card>

        {profile ? (
          <p className="text-xs text-muted-foreground">
            Last updated {new Date(profile.updated_at).toLocaleString()}
          </p>
        ) : null}
      </div>
    </AtlasShell>
  );
}

function ProfileField({
  label,
  onChange,
  value,
}: {
  label: string;
  onChange: (value: string) => void;
  value: string;
}) {
  return (
    <TextField
      label={label}
      onChange={(event: ChangeEvent<HTMLInputElement>) => onChange(event.target.value)}
      value={value}
    />
  );
}
