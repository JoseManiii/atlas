import Link from "next/link";
import {
  ArrowLeft,
  ArrowUpRight,
  Building2,
  MapPin,
  Plus,
  ShieldCheck,
  Users,
  Warehouse,
  type LucideIcon,
} from "lucide-react";
import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { companies, type CompanyRecord } from "@/features/company-domain/company-data";

export function CompanyManagementPage() {
  return (
    <main className="min-h-screen bg-[#f7f5f0] px-4 py-5 text-foreground sm:px-6 lg:px-8">
      <div className="mx-auto w-full max-w-[1320px]">
        <ManagementHeader
          eyebrow="Company Domain"
          title="Companies"
          description="Manage tenant companies, users, and warehouse operating locations."
        />

        <div className="mt-5 grid gap-4 md:grid-cols-3">
          <SummaryCard icon={Building2} label="Companies" value={String(companies.length)} />
          <SummaryCard
            icon={Users}
            label="Users"
            value={String(companies.reduce((total, company) => total + company.users.length, 0))}
          />
          <SummaryCard
            icon={Warehouse}
            label="Warehouses"
            value={String(companies.reduce((total, company) => total + company.warehouses.length, 0))}
          />
        </div>

        <Card className="mt-5">
          <CardHeader className="flex-row items-center justify-between gap-3">
            <div>
              <CardTitle>Company directory</CardTitle>
              <p className="text-sm text-muted-foreground">Static prototype data for the management UI.</p>
            </div>
            <Button>
              <Plus className="size-4" />
              New Company
            </Button>
          </CardHeader>
          <CardContent>
            <div className="grid gap-3">
              {companies.map((company) => (
                <Link
                  className="grid gap-4 rounded-lg border border-border bg-background p-4 transition hover:border-stone-300 hover:bg-stone-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 lg:grid-cols-[1.3fr_0.8fr_0.8fr_auto]"
                  href={`/companies/${company.id}`}
                  key={company.id}
                >
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <Badge tone={company.status === "Active" ? "green" : "amber"}>
                        {company.status}
                      </Badge>
                      <Badge tone="neutral">{company.currency}</Badge>
                    </div>
                    <p className="mt-3 font-medium text-stone-950">{company.name}</p>
                    <p className="mt-1 text-sm text-muted-foreground">{company.industry}</p>
                  </div>
                  <DirectoryStat label="Users" value={String(company.users.length)} />
                  <DirectoryStat label="Warehouses" value={String(company.warehouses.length)} />
                  <span className="inline-flex h-9 items-center justify-center gap-2 self-center rounded-md bg-secondary px-3 text-sm font-medium text-secondary-foreground">
                    Open
                    <ArrowUpRight className="size-4" />
                  </span>
                </Link>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </main>
  );
}

export function CompanyDetailPage({ company }: { company: CompanyRecord }) {
  return (
    <main className="min-h-screen bg-[#f7f5f0] px-4 py-5 text-foreground sm:px-6 lg:px-8">
      <div className="mx-auto w-full max-w-[1320px]">
        <Button asChild size="sm" variant="ghost">
          <Link href="/companies">
            <ArrowLeft className="size-4" />
            Companies
          </Link>
        </Button>

        <ManagementHeader
          eyebrow="Company Profile"
          title={company.name}
          description={`${company.industry} operating in ${company.currency} / ${company.timezone}.`}
        />

        <div className="mt-5 grid gap-4 lg:grid-cols-4">
          <SummaryCard icon={ShieldCheck} label="Status" value={company.status} />
          <SummaryCard icon={Users} label="Users" value={String(company.users.length)} />
          <SummaryCard icon={Warehouse} label="Warehouses" value={String(company.warehouses.length)} />
          <SummaryCard icon={MapPin} label="Timezone" value={company.timezone} />
        </div>

        <div className="mt-5 grid gap-5 xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
          <ManagementTable
            actionLabel="Invite User"
            columns={["Name", "Email", "Role", "Status"]}
            icon={<Users className="size-4" />}
            rows={company.users.map((user) => [
              `${user.firstName} ${user.lastName}`,
              user.email,
              user.role,
              user.status,
            ])}
            title="Users"
          />
          <ManagementTable
            actionLabel="Add Warehouse"
            columns={["Warehouse", "Code", "Location", "Status"]}
            icon={<Warehouse className="size-4" />}
            rows={company.warehouses.map((warehouse) => [
              warehouse.name,
              warehouse.code,
              `${warehouse.city}, ${warehouse.region}`,
              warehouse.status,
            ])}
            title="Warehouses"
          />
        </div>
      </div>
    </main>
  );
}

function ManagementHeader({
  description,
  eyebrow,
  title,
}: {
  description: string;
  eyebrow: string;
  title: string;
}) {
  return (
    <header className="mt-3 flex flex-col gap-3 border-b border-stone-200 pb-5 lg:flex-row lg:items-end lg:justify-between">
      <div>
        <p className="text-sm font-medium text-muted-foreground">{eyebrow}</p>
        <h1 className="mt-2 text-3xl font-semibold tracking-normal text-stone-950 sm:text-4xl">
          {title}
        </h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">{description}</p>
      </div>
      <div className="flex flex-wrap gap-2">
        <Button variant="outline">Export</Button>
        <Button variant="secondary">Review Audit</Button>
      </div>
    </header>
  );
}

function SummaryCard({
  icon: Icon,
  label,
  value,
}: {
  icon: LucideIcon;
  label: string;
  value: string;
}) {
  return (
    <Card>
      <CardContent className="flex min-h-[116px] items-center justify-between gap-4 p-4">
        <div>
          <p className="text-sm text-muted-foreground">{label}</p>
          <p className="mt-2 text-2xl font-semibold tracking-normal text-stone-950">{value}</p>
        </div>
        <span className="flex size-10 items-center justify-center rounded-md border border-border bg-background">
          <Icon className="size-5 text-stone-700" />
        </span>
      </CardContent>
    </Card>
  );
}

function DirectoryStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="self-center">
      <p className="text-xs font-medium uppercase tracking-normal text-muted-foreground">{label}</p>
      <p className="mt-1 text-lg font-semibold text-stone-950">{value}</p>
    </div>
  );
}

function ManagementTable({
  actionLabel,
  columns,
  icon,
  rows,
  title,
}: {
  actionLabel: string;
  columns: string[];
  icon: ReactNode;
  rows: string[][];
  title: string;
}) {
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <span className="flex size-8 items-center justify-center rounded-md border border-border bg-background">
            {icon}
          </span>
          <CardTitle>{title}</CardTitle>
        </div>
        <Button size="sm" variant="outline">
          <Plus className="size-3.5" />
          {actionLabel}
        </Button>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[560px] text-left text-sm">
            <thead className="border-b border-border text-xs uppercase text-muted-foreground">
              <tr>
                {columns.map((column) => (
                  <th className="py-3 pr-4 font-medium" key={column}>
                    {column}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {rows.map((row) => (
                <tr key={row.join("-")}>
                  {row.map((cell, index) => (
                    <td
                      className={`py-4 pr-4 ${index === 0 ? "font-medium text-stone-950" : "text-stone-700"}`}
                      key={cell}
                    >
                      {index === row.length - 1 ? <Badge tone={badgeTone(cell)}>{cell}</Badge> : cell}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
}

function badgeTone(value: string): "neutral" | "green" | "amber" {
  if (value === "Active") {
    return "green";
  }
  if (value === "Maintenance" || value === "Invited") {
    return "amber";
  }
  return "neutral";
}
