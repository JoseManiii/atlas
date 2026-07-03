"use client";

import Link from "next/link";
import {
  ArrowLeft,
  CheckCircle2,
  Circle,
  ClipboardCheck,
  Clock3,
  FilePenLine,
  RotateCcw,
  Save,
  Send,
  SlidersHorizontal,
} from "lucide-react";
import { useMemo, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { ActionItem } from "@/features/actions/action-data";

type WorkflowStatus = "Draft" | "Approved" | "Modified" | "Completed" | "Returned";

export function ActionWorkspace({ action }: { action: ActionItem }) {
  const [selectedStepId, setSelectedStepId] = useState(action.recommendedSteps[0]?.id ?? "");
  const [notes, setNotes] = useState(action.startingNote);
  const [status, setStatus] = useState<WorkflowStatus>("Draft");

  const selectedStep = useMemo(
    () => action.recommendedSteps.find((step) => step.id === selectedStepId),
    [action.recommendedSteps, selectedStepId],
  );

  return (
    <main className="min-h-screen bg-[#f7f5f0] text-foreground">
      <div className="mx-auto flex w-full max-w-[1440px] flex-col px-4 py-4 sm:px-6 lg:px-8">
        <div className="mb-4 flex flex-col gap-3 border-b border-stone-200 pb-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="min-w-0">
            <Button asChild size="sm" variant="ghost">
              <Link href="/">
                <ArrowLeft className="size-4" />
                Today
              </Link>
            </Button>
            <div className="mt-3 flex flex-wrap items-center gap-2">
              <Badge tone={action.tone}>{action.priority}</Badge>
              <Badge tone="neutral">{action.owner}</Badge>
              <Badge tone="blue">Due {action.due}</Badge>
              <Badge tone={statusTone(status)}>{status}</Badge>
            </div>
            <h1 className="mt-3 max-w-4xl text-3xl font-semibold tracking-normal text-stone-950 sm:text-4xl">
              {action.title}
            </h1>
          </div>

          <div className="flex flex-wrap gap-2">
            <WorkflowButton icon={CheckCircle2} label="Approve" onClick={() => setStatus("Approved")} />
            <WorkflowButton
              icon={SlidersHorizontal}
              label="Modify"
              onClick={() => setStatus("Modified")}
              variant="outline"
            />
            <WorkflowButton
              icon={ClipboardCheck}
              label="Complete"
              onClick={() => setStatus("Completed")}
              variant="secondary"
            />
            <WorkflowButton
              icon={RotateCcw}
              label="Return"
              onClick={() => setStatus("Returned")}
              variant="ghost"
            />
          </div>
        </div>

        <div className="grid gap-5 xl:grid-cols-[minmax(0,1.25fr)_minmax(360px,0.75fr)]">
          <section className="min-w-0 space-y-5">
            <Card>
              <CardHeader>
                <CardTitle>Situation summary</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <p className="max-w-4xl text-base leading-7 text-stone-700">{action.summary}</p>
                <div className="rounded-lg border border-border bg-stone-50 p-4">
                  <p className="text-sm font-medium text-stone-950">Selected recommendation</p>
                  <p className="mt-1 text-sm text-muted-foreground">
                    {selectedStep?.label ?? "Choose a recommended next step."}
                  </p>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Operational impact</CardTitle>
              </CardHeader>
              <CardContent className="grid gap-3 md:grid-cols-2">
                <ImpactItem label="Revenue" value={action.impact.revenue} />
                <ImpactItem label="Customers" value={action.impact.customers} />
                <ImpactItem label="Operations" value={action.impact.operations} />
                <ImpactItem label="Risk" value={action.impact.risk} />
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Recommended next steps</CardTitle>
                <p className="text-sm text-muted-foreground">
                  Select the path Atlas should prepare for operator execution.
                </p>
              </CardHeader>
              <CardContent className="grid gap-3">
                {action.recommendedSteps.map((step) => {
                  const isSelected = step.id === selectedStepId;
                  return (
                    <button
                      className={`flex min-h-[96px] items-start gap-3 rounded-lg border p-4 text-left transition ${
                        isSelected
                          ? "border-primary bg-primary/5"
                          : "border-border bg-background hover:border-stone-300 hover:bg-stone-50"
                      }`}
                      key={step.id}
                      onClick={() => setSelectedStepId(step.id)}
                      type="button"
                    >
                      <span className="mt-0.5 text-primary">
                        {isSelected ? <CheckCircle2 className="size-5" /> : <Circle className="size-5" />}
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="flex flex-wrap items-center gap-2">
                          <span className="font-medium text-stone-950">{step.label}</span>
                          <Badge tone="neutral">{step.owner}</Badge>
                        </span>
                        <span className="mt-2 block text-sm leading-6 text-muted-foreground">
                          {step.detail}
                        </span>
                      </span>
                    </button>
                  );
                })}
              </CardContent>
            </Card>
          </section>

          <aside className="space-y-5">
            <Card>
              <CardHeader>
                <CardTitle>Timeline</CardTitle>
                <p className="text-sm text-muted-foreground">Relevant events that led to this action.</p>
              </CardHeader>
              <CardContent className="space-y-4">
                {action.timeline.map((event, index) => (
                  <div className="grid grid-cols-[28px_1fr] gap-3" key={`${event.time}-${event.title}`}>
                    <div className="flex flex-col items-center">
                      <span className="flex size-7 items-center justify-center rounded-md border border-border bg-background">
                        <Clock3 className="size-3.5 text-stone-600" />
                      </span>
                      {index < action.timeline.length - 1 && <span className="mt-2 h-full w-px bg-border" />}
                    </div>
                    <div className="pb-4">
                      <div className="flex flex-wrap items-center gap-2">
                        <p className="text-sm font-medium text-stone-950">{event.title}</p>
                        <Badge tone="neutral">{event.time}</Badge>
                      </div>
                      <p className="mt-1 text-sm leading-6 text-muted-foreground">{event.detail}</p>
                      <p className="mt-2 text-xs font-medium text-stone-500">{event.actor}</p>
                    </div>
                  </div>
                ))}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Notes</CardTitle>
                <p className="text-sm text-muted-foreground">Operator notes stay local in this prototype.</p>
              </CardHeader>
              <CardContent className="space-y-3">
                <textarea
                  className="min-h-[154px] w-full resize-none rounded-md border border-input bg-background p-3 text-sm leading-6 outline-none ring-offset-background transition focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                  onChange={(event) => setNotes(event.target.value)}
                  value={notes}
                />
                <div className="flex items-center justify-between gap-3">
                  <p className="text-xs text-muted-foreground">{notes.length} characters</p>
                  <Button size="sm" variant="outline">
                    <Save className="size-3.5" />
                    Save Note
                  </Button>
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Action packet</CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <PacketRow label="Priority" value={action.priority} />
                <PacketRow label="Owner" value={action.owner} />
                <PacketRow label="Decision due" value={action.due} />
                <PacketRow label="Current state" value={status} />
                <Button className="mt-2 w-full" variant="secondary">
                  <FilePenLine className="size-4" />
                  Draft Update
                </Button>
                <Button className="w-full">
                  <Send className="size-4" />
                  Send to Queue
                </Button>
              </CardContent>
            </Card>
          </aside>
        </div>
      </div>
    </main>
  );
}

function WorkflowButton({
  icon: Icon,
  label,
  onClick,
  variant = "primary",
}: {
  icon: typeof CheckCircle2;
  label: string;
  onClick: () => void;
  variant?: "primary" | "secondary" | "ghost" | "outline";
}) {
  return (
    <Button onClick={onClick} variant={variant}>
      <Icon className="size-4" />
      {label}
    </Button>
  );
}

function ImpactItem({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-border bg-background p-4">
      <p className="text-xs font-medium uppercase tracking-normal text-muted-foreground">{label}</p>
      <p className="mt-2 text-sm font-medium leading-6 text-stone-950">{value}</p>
    </div>
  );
}

function PacketRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex min-h-10 items-center justify-between gap-4 border-b border-border py-2 last:border-b-0">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span className="text-right text-sm font-medium text-stone-950">{value}</span>
    </div>
  );
}

function statusTone(status: WorkflowStatus) {
  if (status === "Approved" || status === "Completed") {
    return "green";
  }
  if (status === "Modified") {
    return "blue";
  }
  if (status === "Returned") {
    return "amber";
  }
  return "neutral";
}
