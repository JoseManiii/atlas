"use client";

import { X } from "lucide-react";
import { useEffect, useRef } from "react";
import type { ChangeEvent, FormEvent } from "react";

import { ReadOnlyField, SelectField, TextAreaField, TextField } from "@/components/form-fields";
import { Button } from "@/components/ui/button";

import {
  type Customer,
  type CustomerFormErrors,
  type CustomerFormValues,
  customerPaymentTermsOptions,
  customerStatusOptions,
} from "./customer-api";

type CustomerDrawerProps = {
  customer?: Customer;
  errors: CustomerFormErrors;
  isSaving: boolean;
  mode: "create" | "edit";
  onChange: (values: CustomerFormValues) => void;
  onClose: () => void;
  onSubmit: () => void;
  values: CustomerFormValues;
};

const requiredFieldOrder: Array<keyof CustomerFormValues> = ["name", "status"];

export function CustomerDrawer({
  customer,
  errors,
  isSaving,
  mode,
  onChange,
  onClose,
  onSubmit,
  values,
}: CustomerDrawerProps) {
  const fieldRefs = useRef<Partial<Record<keyof CustomerFormValues, HTMLElement | null>>>({});

  useEffect(() => {
    const firstInvalidField = requiredFieldOrder.find((field) => errors[field]);
    if (firstInvalidField) {
      fieldRefs.current[firstInvalidField]?.focus();
    }
  }, [errors]);

  function update(field: keyof CustomerFormValues) {
    return (event: ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
      onChange({ ...values, [field]: event.target.value });
    };
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onSubmit();
  }

  return (
    <div className="fixed inset-0 z-50 bg-stone-950/20">
      <div className="ml-auto flex h-full w-full max-w-3xl flex-col border-l border-stone-200 bg-white shadow-xl">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-stone-200 bg-white px-6 py-4">
          <div>
            <h2 className="text-lg font-semibold tracking-normal text-stone-950">
              {mode === "create" ? "New Customer" : "Edit Customer"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {mode === "create"
                ? "Customer ID will be assigned automatically."
                : `Customer ID ${customer?.customer_id}`}
            </p>
          </div>
          <Button aria-label="Close drawer" onClick={onClose} size="icon" type="button" variant="ghost">
            <X className="size-4" />
          </Button>
        </div>

        <form className="flex min-h-0 flex-1 flex-col" noValidate onSubmit={submit}>
          <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5">
            <div className="grid gap-5">
              <section className="grid gap-4">
                <SectionTitle title="General" />
                <div className="grid gap-4 sm:grid-cols-2">
                  <ReadOnlyField label="Customer ID" value={customer?.customer_id ?? "Auto-generated"} />
                  <TextField
                    error={errors.name}
                    label="Customer Name"
                    onChange={update("name")}
                    ref={(node) => {
                      fieldRefs.current.name = node;
                    }}
                    required
                    value={values.name}
                  />
                  <TextField label="Tax ID" onChange={update("tax_id")} value={values.tax_id} />
                  <SelectField
                    label="Payment Terms"
                    onChange={update("payment_terms")}
                    value={values.payment_terms}
                  >
                    <option value="">Not set</option>
                    {customerPaymentTermsOptions.map((term) => (
                      <option key={term} value={term}>
                        {term}
                      </option>
                    ))}
                  </SelectField>
                  <TextField
                    label="Credit Limit"
                    min="0"
                    onChange={update("credit_limit")}
                    step="0.01"
                    type="number"
                    value={values.credit_limit}
                  />
                  <SelectField
                    error={errors.status}
                    label="Status"
                    onChange={update("status")}
                    ref={(node) => {
                      fieldRefs.current.status = node;
                    }}
                    required
                    value={values.status}
                  >
                    <option value="">Select status</option>
                    {customerStatusOptions.map((status) => (
                      <option key={status} value={status}>
                        {status === "active" ? "Active" : "Inactive"}
                      </option>
                    ))}
                  </SelectField>
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Contact" />
                <div className="grid gap-4 sm:grid-cols-2">
                  <TextField label="Contact Name" onChange={update("contact_name")} value={values.contact_name} />
                  <TextField label="Phone" onChange={update("phone")} value={values.phone} />
                  <TextField label="Email" onChange={update("email")} type="email" value={values.email} />
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Billing Address" />
                <TextField
                  label="Billing Street Address"
                  onChange={update("billing_street")}
                  value={values.billing_street}
                />
                <div className="grid gap-4 sm:grid-cols-2">
                  <TextField label="Billing City" onChange={update("billing_city")} value={values.billing_city} />
                  <TextField label="Billing State" onChange={update("billing_state")} value={values.billing_state} />
                  <TextField
                    label="Billing ZIP Code"
                    onChange={update("billing_zip_code")}
                    value={values.billing_zip_code}
                  />
                  <TextField
                    label="Billing Country"
                    onChange={update("billing_country")}
                    value={values.billing_country}
                  />
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Shipping Address" />
                <TextField
                  label="Shipping Street Address"
                  onChange={update("shipping_street")}
                  value={values.shipping_street}
                />
                <div className="grid gap-4 sm:grid-cols-2">
                  <TextField
                    label="Shipping City"
                    onChange={update("shipping_city")}
                    value={values.shipping_city}
                  />
                  <TextField
                    label="Shipping State"
                    onChange={update("shipping_state")}
                    value={values.shipping_state}
                  />
                  <TextField
                    label="Shipping ZIP Code"
                    onChange={update("shipping_zip_code")}
                    value={values.shipping_zip_code}
                  />
                  <TextField
                    label="Shipping Country"
                    onChange={update("shipping_country")}
                    value={values.shipping_country}
                  />
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Notes" />
                <TextAreaField label="Notes" onChange={update("notes")} value={values.notes} />
              </section>
            </div>
          </div>

          <div className="sticky bottom-0 flex justify-end gap-2 border-t border-stone-200 bg-white px-6 py-4">
            <Button disabled={isSaving} onClick={onClose} type="button" variant="outline">
              Cancel
            </Button>
            <Button disabled={isSaving} type="submit">
              {isSaving ? "Saving..." : "Save Customer"}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}

function SectionTitle({ title }: { title: string }) {
  return <h3 className="text-xs font-semibold uppercase tracking-normal text-muted-foreground">{title}</h3>;
}
