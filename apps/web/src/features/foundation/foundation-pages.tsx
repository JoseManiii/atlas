"use client";

import { AtlasShell } from "@/layouts/atlas-shell";

type FoundationPageProps = {
  description: string;
  title: string;
};

export function FoundationPage({ description, title }: FoundationPageProps) {
  return (
    <AtlasShell>
      <header className="border-b border-stone-200 pb-5">
        <h1 className="text-3xl font-semibold tracking-normal text-stone-950 sm:text-4xl">
          {title}
        </h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">
          {description}
        </p>
      </header>

      <section className="mt-5 rounded-lg border border-dashed border-stone-300 bg-white/70 p-8">
        <p className="text-sm font-medium text-stone-950">Empty foundation</p>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">
          This module is intentionally blank. Fields, workflows, tables, and actions will be added
          only after they are designed and approved.
        </p>
      </section>
    </AtlasShell>
  );
}

