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
  type Vendor,
  type VendorFormErrors,
  type VendorFormValues,
  emptyVendorFormValues,
  paymentTermsOptions,
  validateVendorForm,
  vendorApi,
} from "./vendor-api";
import { VendorDrawer } from "./vendor-drawer";

export function VendorsPage() {
  const toast = useAtlasToast();
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [paymentTerms, setPaymentTerms] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [formValues, setFormValues] = useState<VendorFormValues>(emptyVendorFormValues);
  const [formErrors, setFormErrors] = useState<VendorFormErrors>({});

  async function loadVendors() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await vendorApi.list({
        payment_terms: paymentTerms,
        search,
        status,
      });
      setVendors(response.items);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load vendors.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadVendors();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search, status, paymentTerms]);

  function openCreateDrawer() {
    setFormValues(emptyVendorFormValues());
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function saveVendor() {
    const errors = validateVendorForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsSaving(true);
    try {
      await vendorApi.create(formValues);
      toast.success("Vendor created.");
      setIsDrawerOpen(false);
      await loadVendors();
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to save vendor.");
    } finally {
      setIsSaving(false);
    }
  }

  const sortedVendors = useMemo(
    () =>
      [...vendors].sort((left, right) =>
        left.name.localeCompare(right.name, undefined, { sensitivity: "base" }),
      ),
    [vendors],
  );

  const rows = useMemo<DataTableRow[]>(
    () =>
      sortedVendors.map((vendor) => ({
        id: vendor.id,
        href: `/vendors/${vendor.id}`,
        cells: {
          contact: vendor.contact_name ?? "Not set",
          name: { content: vendor.name, title: vendor.name },
          payment_terms: vendor.payment_terms ?? "Not set",
          phone: vendor.phone ?? "Not set",
          status: <VendorStatusBadge status={vendor.status} />,
        },
      })),
    [sortedVendors],
  );

  return (
    <AtlasShell>
      <div className="space-y-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Vendors</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Simple supplier master records for future purchase orders.
            </p>
          </div>
          <Button onClick={openCreateDrawer} type="button">
            <Plus className="size-4" />
            New Vendor
          </Button>
        </div>

        <Card>
          <CardContent className="space-y-4 p-4">
            <div className="grid gap-3 lg:grid-cols-[minmax(0,1fr)_180px_200px]">
              <label className="grid gap-1.5 text-sm font-medium text-stone-800">
                Search
                <input
                  className="h-10 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                  onChange={(event) => setSearch(event.target.value)}
                  placeholder="Vendor ID, name, or contact"
                  value={search}
                />
              </label>
              <label className="grid gap-1.5 text-sm font-medium text-stone-800">
                Status
                <select
                  className="h-10 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                  onChange={(event) => setStatus(event.target.value)}
                  value={status}
                >
                  <option value="">All statuses</option>
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </label>
              <label className="grid gap-1.5 text-sm font-medium text-stone-800">
                Payment Terms
                <select
                  className="h-10 rounded-md border border-input bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20"
                  onChange={(event) => setPaymentTerms(event.target.value)}
                  value={paymentTerms}
                >
                  <option value="">All terms</option>
                  {paymentTermsOptions.map((term) => (
                    <option key={term} value={term}>
                      {term}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            {isLoading ? (
              <AtlasLoadingState body="Loading vendor records." title="Loading vendors" />
            ) : error ? (
              <AtlasErrorState body={error} onRetry={loadVendors} title="Unable to load vendors" />
            ) : vendors.length === 0 ? (
              <AtlasEmptyState
                action={
                  <Button onClick={openCreateDrawer} type="button">
                    <Plus className="size-4" />
                    New Vendor
                  </Button>
                }
                body="Create your first supplier record when you are ready."
                title="No vendors yet"
              />
            ) : (
              <DataTable
                columns={[
                  { key: "name", label: "Vendor Name" },
                  { key: "contact", label: "Contact" },
                  { key: "phone", label: "Phone", className: "w-[150px]" },
                  { key: "payment_terms", label: "Payment Terms", className: "w-[160px]" },
                  { key: "status", label: "Status", className: "w-[120px]" },
                ]}
                emptyMessage="No vendors match these filters."
                rows={rows}
              />
            )}
          </CardContent>
        </Card>
      </div>

      {isDrawerOpen ? (
        <VendorDrawer
          isSaving={isSaving}
          errors={formErrors}
          mode="create"
          onChange={(values) => {
            setFormValues(values);
            if (Object.keys(formErrors).length > 0) {
              setFormErrors(validateVendorForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={saveVendor}
          values={formValues}
        />
      ) : null}
    </AtlasShell>
  );
}

export function VendorStatusBadge({ status }: { status: Vendor["status"] }) {
  return (
    <Badge tone={status === "active" ? "green" : "neutral"}>
      {status === "active" ? "Active" : "Inactive"}
    </Badge>
  );
}
