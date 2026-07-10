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
  type Customer,
  type CustomerFormErrors,
  type CustomerFormValues,
  customerApi,
  formValuesFromCustomer,
  formatCustomerMoney,
  validateCustomerForm,
} from "./customer-api";
import { CustomerDrawer } from "./customer-drawer";
import { CustomerStatusBadge } from "./customers-page";

export function CustomerDetailPage({ customerId }: { customerId: string }) {
  const toast = useAtlasToast();
  const [customer, setCustomer] = useState<Customer | null>(null);
  const [formValues, setFormValues] = useState<CustomerFormValues | null>(null);
  const [formErrors, setFormErrors] = useState<CustomerFormErrors>({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);
  const [isSaving, setIsSaving] = useState(false);

  async function loadCustomer() {
    setIsLoading(true);
    setError(null);
    try {
      const response = await customerApi.detail(customerId);
      setCustomer(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load customer.");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadCustomer();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [customerId]);

  function openEditDrawer() {
    if (!customer) return;
    setFormValues(formValuesFromCustomer(customer));
    setFormErrors({});
    setIsDrawerOpen(true);
  }

  async function saveCustomer() {
    if (!formValues || !customer) return;
    const errors = validateCustomerForm(formValues);
    setFormErrors(errors);
    if (Object.keys(errors).length > 0) {
      return;
    }

    setIsSaving(true);
    try {
      const updated = await customerApi.update(customer.id, formValues);
      setCustomer(updated);
      toast.success("Customer updated.");
      setIsDrawerOpen(false);
    } catch (saveError) {
      toast.error(saveError instanceof Error ? saveError.message : "Unable to update customer.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <AtlasShell>
      {isLoading ? (
        <AtlasLoadingState body="Loading customer details." title="Loading customer" />
      ) : error ? (
        <AtlasErrorState body={error} onRetry={loadCustomer} title="Unable to load customer" />
      ) : customer ? (
        <div className="space-y-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <Link
                className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-stone-950"
                href="/customers"
              >
                <ArrowLeft className="size-4" />
                Customers
              </Link>
              <div className="mt-3 flex flex-wrap items-center gap-3">
                <h1 className="text-2xl font-semibold tracking-normal text-stone-950">{customer.name}</h1>
                <CustomerStatusBadge status={customer.status} />
              </div>
              <p className="mt-1 text-sm text-muted-foreground">Customer ID {customer.customer_id}</p>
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
                    ["Customer Name", customer.name],
                    ["Customer ID", customer.customer_id],
                    ["Tax ID", customer.tax_id],
                    ["Payment Terms", customer.payment_terms],
                    ["Credit Limit", formatCustomerMoney(customer.credit_limit)],
                    ["Status", customer.status === "active" ? "Active" : "Inactive"],
                  ]}
                  title="General"
                />
                <DetailSection
                  items={[
                    ["Contact Name", customer.contact_name],
                    ["Phone", customer.phone],
                    ["Email", customer.email],
                  ]}
                  title="Contact"
                />
                <DetailSection
                  items={[
                    ["Billing Street Address", customer.billing_street],
                    ["Billing City", customer.billing_city],
                    ["Billing State", customer.billing_state],
                    ["Billing ZIP Code", customer.billing_zip_code],
                    ["Billing Country", customer.billing_country],
                  ]}
                  title="Billing Address"
                />
                <DetailSection
                  items={[
                    ["Shipping Street Address", customer.shipping_street],
                    ["Shipping City", customer.shipping_city],
                    ["Shipping State", customer.shipping_state],
                    ["Shipping ZIP Code", customer.shipping_zip_code],
                    ["Shipping Country", customer.shipping_country],
                  ]}
                  title="Shipping Address"
                />
              </CardContent>
            </Card>

            <Card>
              <CardContent className="space-y-4 p-5">
                <h2 className="text-sm font-semibold text-stone-950">Notes</h2>
                <p className="whitespace-pre-wrap text-sm leading-6 text-stone-700">
                  {customer.notes || "Not set"}
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      ) : null}

      {isDrawerOpen && customer && formValues ? (
        <CustomerDrawer
          customer={customer}
          errors={formErrors}
          isSaving={isSaving}
          mode="edit"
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
