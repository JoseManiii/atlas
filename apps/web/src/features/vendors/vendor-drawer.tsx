"use client";

import { X } from "lucide-react";
import { useEffect, useRef } from "react";
import type { ChangeEvent, FormEvent } from "react";

import { ReadOnlyField, SelectField, TextAreaField, TextField } from "@/components/form-fields";
import { Button } from "@/components/ui/button";

import {
  type Vendor,
  type VendorFormErrors,
  type VendorFormValues,
  paymentTermsOptions,
  vendorStatusOptions,
} from "./vendor-api";

type VendorDrawerProps = {
  errors: VendorFormErrors;
  isSaving: boolean;
  mode: "create" | "edit";
  onChange: (values: VendorFormValues) => void;
  onClose: () => void;
  onSubmit: () => void;
  values: VendorFormValues;
  vendor?: Vendor;
};

const requiredFieldOrder: Array<keyof VendorFormValues> = ["name"];

export function VendorDrawer({
  errors,
  isSaving,
  mode,
  onChange,
  onClose,
  onSubmit,
  values,
  vendor,
}: VendorDrawerProps) {
  const fieldRefs = useRef<Partial<Record<keyof VendorFormValues, HTMLElement | null>>>({});

  useEffect(() => {
    const firstInvalidField = requiredFieldOrder.find((field) => errors[field]);
    if (firstInvalidField) {
      fieldRefs.current[firstInvalidField]?.focus();
    }
  }, [errors]);

  function update(field: keyof VendorFormValues) {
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
      <div className="ml-auto flex h-full w-full max-w-2xl flex-col border-l border-stone-200 bg-white shadow-xl">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-stone-200 bg-white px-6 py-4">
          <div>
            <h2 className="text-lg font-semibold tracking-normal text-stone-950">
              {mode === "create" ? "New Vendor" : "Edit Vendor"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {mode === "create"
                ? "Vendor ID will be assigned automatically."
                : `Vendor ID ${vendor?.vendor_id}`}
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
                  <ReadOnlyField label="Vendor ID" value={vendor?.vendor_id ?? "Auto-generated"} />
                  <TextField
                    error={errors.name}
                    label="Vendor Name"
                    onChange={update("name")}
                    ref={(node) => {
                      fieldRefs.current.name = node;
                    }}
                    required
                    value={values.name}
                  />
                  <TextField label="Tax ID" value={values.tax_id} onChange={update("tax_id")} />
                  <SelectField label="Payment Terms" value={values.payment_terms} onChange={update("payment_terms")}>
                    <option value="">Not set</option>
                    {paymentTermsOptions.map((term) => (
                      <option key={term} value={term}>
                        {term}
                      </option>
                    ))}
                  </SelectField>
                  <SelectField label="Status" value={values.status} onChange={update("status")}>
                    {vendorStatusOptions.map((status) => (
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
                  <TextField label="Contact Name" value={values.contact_name} onChange={update("contact_name")} />
                  <TextField label="Phone" value={values.phone} onChange={update("phone")} />
                  <TextField label="Email" type="email" value={values.email} onChange={update("email")} />
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Address" />
                <TextField label="Street" value={values.street} onChange={update("street")} />
                <div className="grid gap-4 sm:grid-cols-2">
                  <TextField label="City" value={values.city} onChange={update("city")} />
                  <TextField label="State" value={values.state} onChange={update("state")} />
                  <TextField label="ZIP Code" value={values.zip_code} onChange={update("zip_code")} />
                  <TextField label="Country" value={values.country} onChange={update("country")} />
                </div>
              </section>

              <section className="grid gap-4">
                <SectionTitle title="Additional" />
                <TextAreaField label="Notes" onChange={update("notes")} value={values.notes} />
              </section>
            </div>
          </div>

          <div className="sticky bottom-0 flex justify-end gap-2 border-t border-stone-200 bg-white px-6 py-4">
            <Button disabled={isSaving} onClick={onClose} type="button" variant="outline">
              Cancel
            </Button>
            <Button disabled={isSaving} type="submit">
              {isSaving ? "Saving..." : "Save Vendor"}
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
