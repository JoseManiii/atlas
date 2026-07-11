"use client";

import { X } from "lucide-react";
import { useEffect, useRef } from "react";
import type { ChangeEvent, FormEvent } from "react";

import { SelectField, TextAreaField, TextField } from "@/components/form-fields";
import { Button } from "@/components/ui/button";

import {
  type ShippingRouteFormErrors,
  type ShippingRouteFormValues,
  formatShippingRouteStatus,
  shippingRouteStatusOptions,
} from "./shipping-api";

type RouteDrawerProps = {
  errors: ShippingRouteFormErrors;
  isSaving: boolean;
  onChange: (values: ShippingRouteFormValues) => void;
  onClose: () => void;
  onSubmit: () => void;
  submitLabel?: string;
  subtitle?: string;
  title?: string;
  values: ShippingRouteFormValues;
};

const requiredFieldOrder: Array<keyof ShippingRouteFormValues> = ["route_name", "route_date"];

export function RouteDrawer({
  errors,
  isSaving,
  onChange,
  onClose,
  onSubmit,
  submitLabel = "Save Route",
  subtitle = "Create a route for selected sales orders.",
  title = "New Route",
  values,
}: RouteDrawerProps) {
  const fieldRefs = useRef<Partial<Record<keyof ShippingRouteFormValues, HTMLElement | null>>>({});

  useEffect(() => {
    const firstInvalidField = requiredFieldOrder.find((field) => errors[field]);
    if (firstInvalidField) {
      fieldRefs.current[firstInvalidField]?.focus();
    }
  }, [errors]);

  function update(field: keyof ShippingRouteFormValues) {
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
      <div className="ml-auto flex h-full w-full max-w-xl flex-col border-l border-stone-200 bg-white shadow-xl">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-stone-200 bg-white px-6 py-4">
          <div>
            <h2 className="text-lg font-semibold tracking-normal text-stone-950">{title}</h2>
            <p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>
          </div>
          <Button aria-label="Close drawer" onClick={onClose} size="icon" type="button" variant="ghost">
            <X className="size-4" />
          </Button>
        </div>

        <form className="flex min-h-0 flex-1 flex-col" noValidate onSubmit={submit}>
          <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5">
            <div className="grid gap-4">
              <TextField
                error={errors.route_name}
                label="Route Name"
                onChange={update("route_name")}
                ref={(node) => {
                  fieldRefs.current.route_name = node;
                }}
                required
                value={values.route_name}
              />
              <TextField
                error={errors.route_date}
                label="Route Date"
                onChange={update("route_date")}
                ref={(node) => {
                  fieldRefs.current.route_date = node;
                }}
                required
                type="date"
                value={values.route_date}
              />
              <SelectField label="Status" onChange={update("status")} value={values.status}>
                {shippingRouteStatusOptions.map((status) => (
                  <option key={status} value={status}>
                    {formatShippingRouteStatus(status)}
                  </option>
                ))}
              </SelectField>
              <TextAreaField label="Notes" onChange={update("notes")} value={values.notes} />
            </div>
          </div>

          <div className="sticky bottom-0 flex justify-end gap-2 border-t border-stone-200 bg-white px-6 py-4">
            <Button disabled={isSaving} onClick={onClose} type="button" variant="outline">
              Cancel
            </Button>
            <Button disabled={isSaving} type="submit">
              {isSaving ? "Saving..." : submitLabel}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
