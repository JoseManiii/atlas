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
  type Vendor,
  type VendorFormErrors,
  type VendorFormValues,
  formValuesFromVendor,
  validateVendorForm,
  vendorApi,
} from "./vendor-api";
import { VendorDrawer } from "./vendor-drawer";
import { VendorStatusBadge } from "./vendors-page";

export function VendorDetailPage({ vendorId }: { vendorId: string }) {
  const toast = useAtlasToast();
  const [vendor, setVendor] = useState<Vendor | null>(null);
  const [formValues, setFormValues] = useState<VendorFormValues | null>(null);
  const [formErrors, setFormErrors] = useState<VendorFormErrors>({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  async function loadVendor() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await vendorApi.detail(vendorId);
      setVendor(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load vendor.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadVendor();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [vendorId]);

  function openEditDrawer() {
    if (!vendor) return;
    setFormValues(formValuesFromVendor(vendor));
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function saveVendor() {
    if (!formValues || !vendor) return;
    const errors = validateVendorForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsSaving(true);
    try {
      const updated = await vendorApi.update(vendor.id, formValues);
      setVendor(updated);
      toast.success("Vendor updated.");
      setIsDrawerOpen(false);
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to update vendor.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading vendor details." title="Loading vendor" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadVendor} title="Unable to load vendor" />
      ) : vendor ? (
        <div className="space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Link
                className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-stone-950"
                href="/vendors"
              >
                <ArrowLeft className="size-4" />
                Vendors
              </Link>
              <div className="mt-3 flex flex-wrap items-center gap-3">
                <h1 className="text-2xl font-semibold tracking-normal text-stone-950">{vendor.name}</h1>
                <VendorStatusBadge status={vendor.status} />
              </div>
              <p className="mt-1 text-sm text-muted-foreground">Vendor ID {vendor.vendor_id}</p>
            </div>
            <Button onClick={openEditDrawer} type="button">
              <Pencil className="size-4" />
              Edit
            </Button>
          </div>

          <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
            <Card>
              <CardContent className="space-y-6 p-5">
                <DetailSection
                  items={[
                    ["Vendor Name", vendor.name],
                    ["Tax ID", vendor.tax_id],
                    ["Payment Terms", vendor.payment_terms],
                    ["Status", vendor.status === "active" ? "Active" : "Inactive"],
                  ]}
                  title="General"
                />
                <DetailSection
                  items={[
                    ["Contact Name", vendor.contact_name],
                    ["Phone", vendor.phone],
                    ["Email", vendor.email],
                  ]}
                  title="Contact"
                />
                <DetailSection
                  items={[
                    ["Street", vendor.street],
                    ["City", vendor.city],
                    ["State", vendor.state],
                    ["ZIP Code", vendor.zip_code],
                    ["Country", vendor.country],
                  ]}
                  title="Address"
                />
              </CardContent>
            </Card>

            <Card>
              <CardContent className="space-y-4 p-5">
                <h2 className="text-sm font-semibold text-stone-950">Notes</h2>
                <p className="whitespace-pre-wrap text-sm leading-6 text-stone-700">
                  {vendor.notes || "Not set"}
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      ) : null}

      {isDrawerOpen && vendor && formValues ? (
        <VendorDrawer
          isSaving={isSaving}
          errors={formErrors}
          mode="edit"
          onChange={(values) => {
            setFormValues(values);
            if (Object.keys(formErrors).length > 0) {
              setFormErrors(validateVendorForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={saveVendor}
          values={formValues}
          vendor={vendor}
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
      <dl className="mt-3 grid gap-3 sm:grid-cols-2">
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
