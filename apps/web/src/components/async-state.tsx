"use client";

import { AlertCircle, Loader2 } from "lucide-react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

export function AtlasLoadingState({
  body = "Preparing the workspace.",
  title = "Loading",
}: {
  body?: string;
  title?: string;
}) {
  return (
    <Card className="mx-auto mt-16 max-w-lg">
      <CardContent className="p-6 text-center">
        <Loader2 className="mx-auto size-6 animate-spin text-muted-foreground" />
        <h1 className="mt-3 text-xl font-semibold tracking-normal text-stone-950">{title}</h1>
        <p className="mt-2 text-sm leading-6 text-muted-foreground">{body}</p>
      </CardContent>
    </Card>
  );
}

export function AtlasErrorState({
  body,
  onRetry,
  title = "Something went wrong",
}: {
  body: string;
  onRetry?: () => void;
  title?: string;
}) {
  return (
    <Card className="mx-auto mt-16 max-w-lg">
      <CardContent className="p-6 text-center">
        <AlertCircle className="mx-auto size-6 text-red-600" />
        <h1 className="mt-3 text-xl font-semibold tracking-normal text-stone-950">{title}</h1>
        <p className="mt-2 text-sm leading-6 text-muted-foreground">{body}</p>
        {onRetry ? (
          <Button className="mt-4" onClick={onRetry} type="button" variant="outline">
            Retry
          </Button>
        ) : null}
      </CardContent>
    </Card>
  );
}

export function AtlasEmptyState({
  action,
  body,
  title,
}: {
  action?: ReactNode;
  body: string;
  title: string;
}) {
  return (
    <div className="rounded-lg border border-dashed border-border bg-background p-8 text-center">
      <p className="text-sm font-medium text-stone-950">{title}</p>
      <p className="mt-1 text-sm leading-6 text-muted-foreground">{body}</p>
      {action ? <div className="mt-4">{action}</div> : null}
    </div>
  );
}
