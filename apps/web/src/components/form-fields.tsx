"use client";

import * as React from "react";

import { cn } from "@/lib/utils";

type BaseFieldProps = {
  error?: string;
  label: string;
  required?: boolean;
};

export const TextField = React.forwardRef<
  HTMLInputElement,
  BaseFieldProps & React.InputHTMLAttributes<HTMLInputElement>
>(({ className, error, label, required = false, ...props }, ref) => (
  <label className="grid gap-1.5 text-sm font-medium text-stone-800">
    <FieldLabel label={label} required={required} />
    <input
      aria-invalid={Boolean(error)}
      className={cn(inputClassName(error), className)}
      ref={ref}
      {...props}
    />
    <FieldError error={error} />
  </label>
));

TextField.displayName = "TextField";

export const SelectField = React.forwardRef<
  HTMLSelectElement,
  BaseFieldProps & React.SelectHTMLAttributes<HTMLSelectElement>
>(({ children, className, error, label, required = false, ...props }, ref) => (
  <label className="grid gap-1.5 text-sm font-medium text-stone-800">
    <FieldLabel label={label} required={required} />
    <select
      aria-invalid={Boolean(error)}
      className={cn(inputClassName(error), className)}
      ref={ref}
      {...props}
    >
      {children}
    </select>
    <FieldError error={error} />
  </label>
));

SelectField.displayName = "SelectField";

export const TextAreaField = React.forwardRef<
  HTMLTextAreaElement,
  BaseFieldProps & React.TextareaHTMLAttributes<HTMLTextAreaElement>
>(({ className, error, label, required = false, ...props }, ref) => (
  <label className="grid gap-1.5 text-sm font-medium text-stone-800">
    <FieldLabel label={label} required={required} />
    <textarea
      aria-invalid={Boolean(error)}
      className={cn(inputClassName(error), "min-h-28 py-2", className)}
      ref={ref}
      {...props}
    />
    <FieldError error={error} />
  </label>
));

TextAreaField.displayName = "TextAreaField";

export function ReadOnlyField({ label, value }: { label: string; value: string }) {
  return (
    <label className="grid gap-1.5 text-sm font-medium text-stone-800">
      <FieldLabel label={label} />
      <input
        className="h-10 rounded-md border border-input bg-stone-50 px-3 text-sm font-normal text-muted-foreground"
        readOnly
        value={value}
      />
    </label>
  );
}

function FieldLabel({ label, required = false }: { label: string; required?: boolean }) {
  return (
    <span>
      {label}
      {required ? <span className="ml-0.5 text-red-600">*</span> : null}
    </span>
  );
}

function FieldError({ error }: { error?: string }) {
  return error ? <span className="text-xs font-medium text-red-600">{error}</span> : null;
}

function inputClassName(error?: string) {
  return cn(
    "h-10 rounded-md border bg-background px-3 text-sm font-normal text-stone-950 outline-none transition focus:border-stone-400 focus:ring-2 focus:ring-ring/20",
    error ? "border-red-500 focus:border-red-500 focus:ring-red-200" : "border-input",
  );
}
