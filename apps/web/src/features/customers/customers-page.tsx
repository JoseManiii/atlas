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
  type Customer,
  type CustomerFormErrors,
  type CustomerFormValues,
  customerApi,
  customerPaymentTermsOptions,
  emptyCustomerFormValues,
  formatCustomerMoney,
  validateCustomerForm,
} from "./customer-api";
import { CustomerDrawer } from "./customer-drawer";

export function CustomersPage() {
  const toast = useAtlasToast();
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [paymentTerms, setPaymentTerms] = useState("");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [formValues, setFormValues] = useState<CustomerFormValues>(emptyCustomerFormValues);
  const [formErrors, setFormErrors] = useState<CustomerFormErrors>({});

  async function loadCustomers() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await customerApi.list({
        payment_terms: paymentTerms,
        search,
        status,
      });
      setCustomers(response.items);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load customers.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadCustomers();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search, status, paymentTerms]);

  function openCreateDrawer() {
    setFormValues(emptyCustomerFormValues());
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function saveCustomer() {
    const errors = validateCustomerForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsSaving(true);
    try {
      await customerApi.create(formValues);
      toast.success("Customer created.");
      setIsDrawerOpen(false);
      await loadCustomers();
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to save customer.");
    } finally {
      setIsSaving(false);
    }
  }

  const sortedCustomers = useMemo(
    () =>
      [...customers].sort((left, right) =>
        left.name.localeCompare(right.name, undefined, { sensitivity: "base" }),
      ),
    [customers],
  );

  const rows = useMemo<DataTableRow[]>(
    () =>
      sortedCustomers.map((customer) => ({
        id: customer.id,
        href: `/customers/${customer.id}`,
        cells: {
          contact: customer.contact_name ?? "Not set",
          credit_limit: formatCustomerMoney(customer.credit_limit),
          name: { content: customer.name, title: customer.name },
          payment_terms: customer.payment_terms ?? "Not set",
          phone: customer.phone ?? "Not set",
          status: <CustomerStatusBadge status={customer.status} />,
        },
      })),
    [sortedCustomers],
  );

  return (
    <AtlasShell>
      <div className="space-y-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-normal text-stone-950">Customers</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Simple sales-side master records for future sales workflows.
            </p>
          </div>
          <Button onClick={openCreateDrawer} type="button">
            <Plus className="size-4" />
            New Customer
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
                  placeholder="Customer name, contact, phone, email, or tax ID"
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
                  {customerPaymentTermsOptions.map((term) => (
                    <option key={term} value={term}>
                      {term}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            {isLoading ? (
              <AtlasLoadingState body="Loading customer records." title="Loading customers" />
            ) : error ? (
              <AtlasErrorState body={error} onRetry={loadCustomers} title="Unable to load customers" />
            ) : customers.length === 0 ? (
              <AtlasEmptyState
                action={
                  <Button onClick={openCreateDrawer} type="button">
                    <Plus className="size-4" />
                    New Customer
                  </Button>
                }
                body="Create your first customer record when you are ready."
                title="No customers yet"
              />
            ) : (
              <DataTable
                columns={[
                  { key: "name", label: "Customer Name" },
                  { key: "contact", label: "Contact" },
                  { key: "phone", label: "Phone", className: "w-[150px]" },
                  { key: "payment_terms", label: "Payment Terms", className: "w-[160px]" },
                  { key: "credit_limit", label: "Credit Limit", className: "w-[140px]" },
                  { key: "status", label: "Status", className: "w-[120px]" },
                ]}
                emptyMessage="No customers match these filters."
                rows={rows}
              />
            )}
          </CardContent>
        </Card>
      </div>

      {isDrawerOpen ? (
        <CustomerDrawer
          errors={formErrors}
          isSaving={isSaving}
          mode="create"
          onChange={(values) => {
            setFormValues(values);
            if (Object.keys(formErrors).length > 0) {
              setFormErrors(validateCustomerForm(values));
            }
          }}
          onClose={() => setIsDrawerOpen(false)}
          onSubmit={saveCustomer}
          values={formValues}
        />
      ) : null}
    </AtlasShell>
  );
}

export function CustomerStatusBadge({ status }: { status: Customer["status"] }) {
  return (
    <Badge tone={status === "active" ? "green" : "neutral"}>
      {status === "active" ? "Active" : "Inactive"}
    </Badge>
  );
}
