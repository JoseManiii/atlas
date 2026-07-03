"use client";

import { ArrowRight, Building2, CalendarDays, LogIn } from "lucide-react";
import type { FormEvent, ReactNode } from "react";
import { useState } from "react";

type Step = "login" | "company" | "today";

type LoginForm = {
  email: string;
  password: string;
};

type CompanyForm = {
  name: string;
  industry: string;
  currency: string;
  timezone: string;
};

const steps: Array<{ id: Step; label: string }> = [
  { id: "login", label: "Login" },
  { id: "company", label: "Create Company" },
  { id: "today", label: "Today" },
];

export function AtlasEntryFlow() {
  const [step, setStep] = useState<Step>("login");
  const [login, setLogin] = useState<LoginForm>({ email: "", password: "" });
  const [company, setCompany] = useState<CompanyForm>({
    name: "",
    industry: "Wholesale Distribution",
    currency: "USD",
    timezone: "America/Puerto_Rico",
  });

  function submitLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStep("company");
  }

  function submitCompany(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setStep("today");
  }

  return (
    <main className="min-h-screen bg-background text-foreground">
      <div className="mx-auto flex min-h-screen w-full max-w-6xl flex-col px-6 py-6">
        <header className="flex items-center justify-between border-b border-border pb-4">
          <div>
            <p className="text-sm font-medium text-muted-foreground">Atlas</p>
            <h1 className="text-xl font-semibold tracking-normal">
              AI Operations System for Distributors
            </h1>
          </div>
          <StepRail currentStep={step} />
        </header>

        <section className="grid flex-1 items-center gap-8 py-8 lg:grid-cols-[minmax(0,0.9fr)_minmax(420px,1fr)]">
          <div className="max-w-xl">
            <p className="text-sm font-medium uppercase tracking-normal text-muted-foreground">
              {steps.find((item) => item.id === step)?.label}
            </p>
            <h2 className="mt-3 text-4xl font-semibold tracking-normal sm:text-5xl">
              {step === "login" && "Start with the operator account."}
              {step === "company" && "Set the company workspace."}
              {step === "today" && "Today is ready."}
            </h2>
            <p className="mt-4 max-w-lg text-base leading-7 text-muted-foreground">
              {step === "login" &&
                "Sign in to open the Atlas workspace foundation for your distribution operation."}
              {step === "company" &&
                "Create the company record that future users, workflows, and operating data will belong to."}
              {step === "today" &&
                "A quiet operating surface for daily priorities, exceptions, and AI-assisted work."}
            </p>
          </div>

          <div className="rounded-lg border border-border bg-card p-6 shadow-sm">
            {step === "login" && (
              <form className="space-y-5" onSubmit={submitLogin}>
                <PanelTitle icon={<LogIn className="size-5" />} title="Login" />
                <Field
                  label="Email"
                  type="email"
                  value={login.email}
                  onChange={(value) => setLogin((current) => ({ ...current, email: value }))}
                  autoComplete="email"
                />
                <Field
                  label="Password"
                  type="password"
                  value={login.password}
                  onChange={(value) => setLogin((current) => ({ ...current, password: value }))}
                  autoComplete="current-password"
                />
                <SubmitButton label="Continue" />
              </form>
            )}

            {step === "company" && (
              <form className="space-y-5" onSubmit={submitCompany}>
                <PanelTitle icon={<Building2 className="size-5" />} title="Create Company" />
                <Field
                  label="Company Name"
                  value={company.name}
                  onChange={(value) => setCompany((current) => ({ ...current, name: value }))}
                  autoComplete="organization"
                />
                <Field
                  label="Industry"
                  value={company.industry}
                  onChange={(value) => setCompany((current) => ({ ...current, industry: value }))}
                />
                <div className="grid gap-4 sm:grid-cols-2">
                  <Field
                    label="Currency"
                    value={company.currency}
                    onChange={(value) =>
                      setCompany((current) => ({ ...current, currency: value.toUpperCase() }))
                    }
                    maxLength={3}
                  />
                  <Field
                    label="Timezone"
                    value={company.timezone}
                    onChange={(value) => setCompany((current) => ({ ...current, timezone: value }))}
                  />
                </div>
                <SubmitButton label="Create Company" />
              </form>
            )}

            {step === "today" && (
              <div className="space-y-6">
                <PanelTitle icon={<CalendarDays className="size-5" />} title="Today" />
                <div className="grid gap-3">
                  <TodayRow label="Company" value={company.name || "Atlas Company"} />
                  <TodayRow label="Industry" value={company.industry} />
                  <TodayRow label="Currency" value={company.currency} />
                  <TodayRow label="Timezone" value={company.timezone} />
                </div>
                <div className="rounded-md border border-border bg-muted/40 p-4">
                  <p className="text-sm font-medium">Operating queue</p>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Orders, inventory exceptions, purchasing work, and AI actions will appear here.
                  </p>
                </div>
              </div>
            )}
          </div>
        </section>
      </div>
    </main>
  );
}

function StepRail({ currentStep }: { currentStep: Step }) {
  const currentIndex = steps.findIndex((step) => step.id === currentStep);

  return (
    <ol className="hidden items-center gap-2 md:flex">
      {steps.map((step, index) => {
        const isActive = index === currentIndex;
        const isComplete = index < currentIndex;

        return (
          <li
            className={`flex h-9 items-center rounded-md border px-3 text-sm ${
              isActive
                ? "border-primary bg-primary text-primary-foreground"
                : isComplete
                  ? "border-border bg-secondary text-secondary-foreground"
                  : "border-border text-muted-foreground"
            }`}
            key={step.id}
          >
            {step.label}
          </li>
        );
      })}
    </ol>
  );
}

function PanelTitle({ icon, title }: { icon: ReactNode; title: string }) {
  return (
    <div className="flex items-center gap-3">
      <div className="flex size-9 items-center justify-center rounded-md border border-border bg-background text-primary">
        {icon}
      </div>
      <h3 className="text-lg font-semibold tracking-normal">{title}</h3>
    </div>
  );
}

function Field({
  label,
  onChange,
  type = "text",
  value,
  autoComplete,
  maxLength,
}: {
  label: string;
  onChange: (value: string) => void;
  type?: string;
  value: string;
  autoComplete?: string;
  maxLength?: number;
}) {
  return (
    <label className="block space-y-2">
      <span className="text-sm font-medium">{label}</span>
      <input
        autoComplete={autoComplete}
        className="h-11 w-full rounded-md border border-input bg-background px-3 text-sm outline-none ring-offset-background transition focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
        maxLength={maxLength}
        onChange={(event) => onChange(event.target.value)}
        required
        type={type}
        value={value}
      />
    </label>
  );
}

function SubmitButton({ label }: { label: string }) {
  return (
    <button
      className="inline-flex h-11 w-full items-center justify-center gap-2 rounded-md bg-primary px-4 text-sm font-medium text-primary-foreground transition hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
      type="submit"
    >
      {label}
      <ArrowRight className="size-4" />
    </button>
  );
}

function TodayRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex min-h-12 items-center justify-between gap-4 border-b border-border py-3 last:border-b-0">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span className="text-right text-sm font-medium">{value}</span>
    </div>
  );
}
