"use client";

import Link from "next/link";
import {
  AlertTriangle,
  ArrowUpRight,
  Bot,
  CalendarDays,
  CheckCircle2,
  ChevronDown,
  ClipboardList,
  Filter,
  RefreshCw,
  Search,
  ShieldCheck,
  Truck,
  Warehouse,
} from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { actionItems, type ActionItem } from "@/features/actions/action-data";

type Tone = "neutral" | "green" | "amber" | "red" | "blue";

const metrics = [
  {
    label: "Orders due today",
    value: "186",
    detail: "42 need review",
    tone: "amber" as Tone,
    icon: ClipboardList,
  },
  {
    label: "Inventory exceptions",
    value: "17",
    detail: "5 high priority",
    tone: "red" as Tone,
    icon: Warehouse,
  },
  {
    label: "Outbound on time",
    value: "94%",
    detail: "+3.2% vs yesterday",
    tone: "green" as Tone,
    icon: Truck,
  },
  {
    label: "AI actions ready",
    value: "28",
    detail: "12 can auto-draft",
    tone: "blue" as Tone,
    icon: Bot,
  },
];

const exceptions = [
  {
    account: "Borinquen Market Group",
    type: "Short allocation",
    impact: "$18.4k",
    status: "Needs buyer",
    eta: "24 min",
    tone: "red" as Tone,
  },
  {
    account: "Metro Hospitality Supply",
    type: "Credit hold",
    impact: "$9.2k",
    status: "Finance review",
    eta: "41 min",
    tone: "amber" as Tone,
  },
  {
    account: "Caribe Fresh Kitchens",
    type: "Route capacity",
    impact: "$6.7k",
    status: "Dispatch queued",
    eta: "58 min",
    tone: "blue" as Tone,
  },
  {
    account: "Atlantic Retail Co-op",
    type: "Price variance",
    impact: "$4.1k",
    status: "AI draft ready",
    eta: "1 hr",
    tone: "green" as Tone,
  },
];

const aiActions = [
  {
    label: "Draft vendor expedite email",
    context: "Harbor Produce PO #14892",
    confidence: "92%",
  },
  {
    label: "Summarize at-risk orders",
    context: "42 orders across 9 accounts",
    confidence: "88%",
  },
  {
    label: "Prepare substitution notes",
    context: "Northline Foods order set",
    confidence: "84%",
  },
];

const timeline = [
  { time: "8:00", label: "Inbound receiving check", state: "Done" },
  { time: "9:30", label: "Priority substitutions", state: "Now" },
  { time: "11:00", label: "Pick wave release", state: "Next" },
  { time: "2:00", label: "Carrier exception review", state: "Later" },
];

export function TodayWorkspace() {
  return (
    <main className="min-h-screen bg-[#f7f5f0] text-foreground">
      <div className="mx-auto flex min-h-screen w-full max-w-[1440px] flex-col">
        <WorkspaceHeader />

        <div className="grid flex-1 lg:grid-cols-[248px_minmax(0,1fr)]">
          <aside className="hidden border-r border-stone-200 bg-white/70 px-4 py-5 lg:block">
            <Sidebar />
          </aside>

          <section className="min-w-0 px-4 py-4 sm:px-6 lg:px-8">
            <div className="mb-5 flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <Badge tone="green">Live operations</Badge>
                  <Badge tone="neutral">Bayamon DC</Badge>
                  <Badge tone="blue">Friday, July 3</Badge>
                </div>
                <h1 className="mt-3 text-3xl font-semibold tracking-normal text-stone-950 sm:text-4xl">
                  Today
                </h1>
              </div>
              <div className="flex flex-wrap gap-2">
                <Button variant="outline">
                  <Filter className="size-4" />
                  Filters
                </Button>
                <Button variant="secondary">
                  <RefreshCw className="size-4" />
                  Refresh
                </Button>
                <Button>
                  <Bot className="size-4" />
                  Review AI Actions
                </Button>
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
              {metrics.map((metric) => (
                <MetricCard key={metric.label} {...metric} />
              ))}
            </div>

            <div className="mt-5 grid gap-5 xl:grid-cols-[minmax(0,1.45fr)_minmax(360px,0.75fr)]">
              <div className="min-w-0 space-y-5">
                <PriorityQueue />
                <ExceptionTable />
              </div>
              <div className="space-y-5">
                <AiActionQueue />
                <DayTimeline />
              </div>
            </div>
          </section>
        </div>
      </div>
    </main>
  );
}

function WorkspaceHeader() {
  return (
    <header className="sticky top-0 z-20 border-b border-stone-200 bg-white/90 backdrop-blur">
      <div className="flex h-16 items-center gap-3 px-4 sm:px-6 lg:px-8">
        <div className="flex min-w-0 flex-1 items-center gap-3">
          <div className="flex size-9 shrink-0 items-center justify-center rounded-md bg-stone-950 text-sm font-semibold text-white">
            A
          </div>
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-stone-950">Atlas</p>
            <p className="truncate text-xs text-muted-foreground">Caribe Wholesale Distribution</p>
          </div>
        </div>

        <div className="hidden h-10 w-full max-w-md items-center gap-2 rounded-md border border-input bg-background px-3 text-sm text-muted-foreground md:flex">
          <Search className="size-4" />
          <span className="truncate">Search orders, vendors, SKUs, accounts</span>
        </div>

        <Button aria-label="Open date controls" size="icon" variant="outline">
          <CalendarDays className="size-4" />
        </Button>
        <Button variant="outline">
          Operations
          <ChevronDown className="size-4" />
        </Button>
      </div>
    </header>
  );
}

function Sidebar() {
  const items = [
    { label: "Today", active: true, href: "/", icon: CalendarDays },
    { label: "Companies", active: false, href: "/companies", icon: Warehouse },
    { label: "Orders", active: false, href: "/", icon: ClipboardList },
    { label: "Inventory", active: false, href: "/", icon: Warehouse },
    { label: "Fulfillment", active: false, href: "/", icon: Truck },
    { label: "AI Actions", active: false, href: "/", icon: Bot },
  ];

  return (
    <nav className="space-y-1">
      {items.map((item) => {
        const Icon = item.icon;
        return (
          <Link
            className={`flex h-10 w-full items-center gap-3 rounded-md px-3 text-sm font-medium transition ${
              item.active
                ? "bg-stone-950 text-white"
                : "text-stone-600 hover:bg-stone-100 hover:text-stone-950"
            }`}
            href={item.href}
            key={item.label}
          >
            <Icon className="size-4" />
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}

function MetricCard({
  detail,
  icon: Icon,
  label,
  tone,
  value,
}: {
  detail: string;
  icon: typeof ClipboardList;
  label: string;
  tone: Tone;
  value: string;
}) {
  return (
    <Card className="min-h-[132px]">
      <CardContent className="flex h-full flex-col justify-between p-4">
        <div className="flex items-start justify-between gap-3">
          <p className="text-sm font-medium text-muted-foreground">{label}</p>
          <span className="flex size-9 shrink-0 items-center justify-center rounded-md border border-border bg-background">
            <Icon className="size-4 text-stone-700" />
          </span>
        </div>
        <div className="mt-5">
          <div className="flex items-end gap-2">
            <p className="text-3xl font-semibold tracking-normal">{value}</p>
            <Badge className="mb-1" tone={tone}>
              {detail}
            </Badge>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

function PriorityQueue() {
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between gap-3">
        <div>
          <CardTitle>Priority queue</CardTitle>
          <p className="text-sm text-muted-foreground">Highest leverage work for the next shift window.</p>
        </div>
        <Button size="sm" variant="outline">
          View all
          <ArrowUpRight className="size-3.5" />
        </Button>
      </CardHeader>
      <CardContent className="grid gap-3">
        {actionItems.map((item: ActionItem) => (
          <Link
            className="grid gap-3 rounded-lg border border-border bg-background p-4 transition hover:border-stone-300 hover:bg-stone-50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 md:grid-cols-[1fr_auto]"
            href={`/actions/${item.id}`}
            key={item.id}
          >
            <div className="min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <Badge tone={item.tone}>{item.owner}</Badge>
                <Badge tone={item.tone}>{item.priority}</Badge>
                <span className="text-xs text-muted-foreground">Due {item.due}</span>
              </div>
              <p className="mt-3 font-medium text-stone-950">{item.title}</p>
              <p className="mt-1 text-sm text-muted-foreground">{item.detail}</p>
            </div>
            <span className="inline-flex h-8 items-center justify-center gap-1.5 self-center rounded-md bg-secondary px-3 text-xs font-medium text-secondary-foreground">
              Open
              <ArrowUpRight className="size-3.5" />
            </span>
          </Link>
        ))}
      </CardContent>
    </Card>
  );
}

function ExceptionTable() {
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between gap-3">
        <div>
          <CardTitle>Exception watchlist</CardTitle>
          <p className="text-sm text-muted-foreground">Accounts and orders most likely to miss promise.</p>
        </div>
        <Badge tone="amber">17 open</Badge>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <table className="w-full min-w-[720px] text-left text-sm">
            <thead className="border-b border-border text-xs uppercase text-muted-foreground">
              <tr>
                <th className="py-3 pr-4 font-medium">Account</th>
                <th className="py-3 pr-4 font-medium">Exception</th>
                <th className="py-3 pr-4 font-medium">Impact</th>
                <th className="py-3 pr-4 font-medium">Status</th>
                <th className="py-3 text-right font-medium">Age</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {exceptions.map((item) => (
                <tr key={`${item.account}-${item.type}`}>
                  <td className="py-4 pr-4 font-medium text-stone-950">{item.account}</td>
                  <td className="py-4 pr-4 text-muted-foreground">{item.type}</td>
                  <td className="py-4 pr-4">{item.impact}</td>
                  <td className="py-4 pr-4">
                    <Badge tone={item.tone}>{item.status}</Badge>
                  </td>
                  <td className="py-4 text-right text-muted-foreground">{item.eta}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
}

function AiActionQueue() {
  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between gap-3">
          <CardTitle>AI action queue</CardTitle>
          <Badge tone="blue">28 ready</Badge>
        </div>
        <p className="text-sm text-muted-foreground">Prepared work awaiting operator review.</p>
      </CardHeader>
      <CardContent className="space-y-3">
        {aiActions.map((item) => (
          <div className="rounded-lg border border-border bg-background p-4" key={item.label}>
            <div className="flex items-start gap-3">
              <span className="flex size-9 shrink-0 items-center justify-center rounded-md bg-sky-50 text-sky-700">
                <Bot className="size-4" />
              </span>
              <div className="min-w-0 flex-1">
                <p className="font-medium text-stone-950">{item.label}</p>
                <p className="mt-1 text-sm text-muted-foreground">{item.context}</p>
                <div className="mt-3 flex items-center justify-between gap-3">
                  <Badge tone="green">{item.confidence} confidence</Badge>
                  <Button size="sm" variant="ghost">
                    Review
                  </Button>
                </div>
              </div>
            </div>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

function DayTimeline() {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Day plan</CardTitle>
        <p className="text-sm text-muted-foreground">Critical operating checkpoints.</p>
      </CardHeader>
      <CardContent className="space-y-4">
        {timeline.map((item) => (
          <div className="grid grid-cols-[52px_1fr_auto] items-center gap-3" key={item.time}>
            <span className="text-sm font-medium text-muted-foreground">{item.time}</span>
            <div className="min-w-0">
              <p className="truncate text-sm font-medium">{item.label}</p>
            </div>
            <Badge tone={timelineTone(item.state)}>{item.state}</Badge>
          </div>
        ))}
        <div className="grid grid-cols-3 gap-2 border-t border-border pt-4">
          <Signal icon={CheckCircle2} label="Stable" value="142" />
          <Signal icon={AlertTriangle} label="At risk" value="31" />
          <Signal icon={ShieldCheck} label="Blocked" value="8" />
        </div>
      </CardContent>
    </Card>
  );
}

function Signal({
  icon: Icon,
  label,
  value,
}: {
  icon: typeof CheckCircle2;
  label: string;
  value: string;
}) {
  return (
    <div className="rounded-md border border-border bg-background p-3">
      <Icon className="size-4 text-stone-600" />
      <p className="mt-3 text-lg font-semibold leading-none">{value}</p>
      <p className="mt-1 text-xs text-muted-foreground">{label}</p>
    </div>
  );
}

function timelineTone(state: string): Tone {
  if (state === "Done") {
    return "green";
  }
  if (state === "Now") {
    return "amber";
  }
  if (state === "Next") {
    return "blue";
  }
  return "neutral";
}
