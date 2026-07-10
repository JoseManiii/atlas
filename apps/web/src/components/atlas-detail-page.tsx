"use client";

import Link from "next/link";
import { ArrowLeft, Archive, Copy, ExternalLink, Pencil, Trash2, Upload, X } from "lucide-react";
import { useEffect, useRef, useState, type ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  documentDownloadUrl,
  listDocuments,
  removeDocument,
  uploadDocument,
  type AtlasDocument,
} from "@/lib/document-api";

type BadgeTone = "neutral" | "green" | "amber" | "red" | "blue";

export type DetailTab<T extends string = string> = {
  id: T;
  label: string;
};

export type DetailHeaderAction = {
  disabled?: boolean;
  label: string;
  onClick: () => void;
  variant?: "primary" | "outline" | "ghost" | "secondary";
};

export function AtlasDetailHeader({
  archiveAction,
  backHref,
  backLabel,
  duplicateAction,
  editAction,
  identifier,
  status,
  statusTone = "neutral",
  title,
}: {
  archiveAction?: DetailHeaderAction;
  backHref: string;
  backLabel: string;
  duplicateAction?: DetailHeaderAction;
  editAction: DetailHeaderAction;
  identifier?: string | null;
  status: string;
  statusTone?: BadgeTone;
  title: string;
}) {
  return (
    <header className="border-b border-stone-200 pb-5">
      <Button asChild size="sm" variant="ghost">
        <Link href={backHref}>
          <ArrowLeft className="size-4" />
          {backLabel}
        </Link>
      </Button>
      <div className="mt-4 flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            {identifier ? <Badge tone="neutral">{identifier}</Badge> : null}
            <Badge tone={statusTone}>{status}</Badge>
          </div>
          <h1 className="mt-3 truncate text-3xl font-semibold tracking-normal text-stone-950 sm:text-4xl">
            {title}
          </h1>
          {identifier ? <p className="mt-1 text-sm text-muted-foreground">{identifier}</p> : null}
        </div>
        <div className="flex flex-wrap gap-2">
          <Button disabled={editAction.disabled} onClick={editAction.onClick} variant={editAction.variant}>
            <Pencil className="size-4" />
            {editAction.label}
          </Button>
          {duplicateAction ? (
            <Button
              disabled={duplicateAction.disabled}
              onClick={duplicateAction.onClick}
              variant={duplicateAction.variant ?? "outline"}
            >
              <Copy className="size-4" />
              {duplicateAction.label}
            </Button>
          ) : null}
          {archiveAction ? (
            <Button
              disabled={archiveAction.disabled}
              onClick={archiveAction.onClick}
              variant={archiveAction.variant ?? "outline"}
            >
              <Archive className="size-4" />
              {archiveAction.label}
            </Button>
          ) : null}
        </div>
      </div>
    </header>
  );
}

export function AtlasKpiCard({
  detail,
  label,
  value,
}: {
  detail?: string;
  label: string;
  value: string;
}) {
  return (
    <Card>
      <CardContent className="flex h-[116px] flex-col justify-between p-4">
        <p className="text-sm font-medium text-muted-foreground">{label}</p>
        <div>
          <p className="truncate text-2xl font-semibold tracking-normal text-stone-950" title={value}>
            {value}
          </p>
          {detail ? <p className="mt-1 truncate text-xs text-muted-foreground">{detail}</p> : null}
        </div>
      </CardContent>
    </Card>
  );
}

export function AtlasDetailTabs<T extends string>({
  activeTab,
  onChange,
  tabs,
}: {
  activeTab: T;
  onChange: (tab: T) => void;
  tabs: readonly DetailTab<T>[];
}) {
  return (
    <div className="rounded-lg border border-border bg-card p-1">
      <div className="grid gap-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-8">
        {tabs.map((tab) => (
          <button
            aria-selected={activeTab === tab.id}
            className={`h-10 rounded-md px-3 text-sm font-medium transition ${
              activeTab === tab.id
                ? "bg-stone-950 text-white"
                : "text-stone-600 hover:bg-stone-100 hover:text-stone-950"
            }`}
            key={tab.id}
            onClick={() => onChange(tab.id)}
            role="tab"
            type="button"
          >
            {tab.label}
          </button>
        ))}
      </div>
    </div>
  );
}

export function AtlasDetailSection({
  action,
  children,
  title,
}: {
  action?: ReactNode;
  children: ReactNode;
  title: string;
}) {
  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between gap-3">
        <CardTitle>{title}</CardTitle>
        {action}
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}

export function AtlasMetadataGrid({ rows }: { rows: Array<[string, string]> }) {
  return (
    <div className="grid gap-3 md:grid-cols-2">
      {rows.map(([label, value]) => (
        <div className="rounded-lg border border-border bg-background p-4" key={label}>
          <p className="text-xs font-medium uppercase tracking-normal text-muted-foreground">{label}</p>
          <p className="mt-2 truncate text-sm font-medium leading-6 text-stone-950" title={value}>
            {value}
          </p>
        </div>
      ))}
    </div>
  );
}

export function AtlasInsightsPanel({
  children,
  title,
}: {
  children: ReactNode;
  title: string;
}) {
  return (
    <aside className="space-y-4 lg:sticky lg:top-6">
      <Card>
        <CardHeader>
          <CardTitle>{title}</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-3">{children}</CardContent>
      </Card>
    </aside>
  );
}

export function AtlasInsightItem({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-border bg-background p-4">
      <p className="text-xs font-medium uppercase tracking-normal text-muted-foreground">{label}</p>
      <p className="mt-2 text-sm font-medium leading-6 text-stone-950">{value}</p>
    </div>
  );
}

export function AtlasUploadEmptyState({
  body = "Drag and drop documents here when uploads are enabled.",
  entityId,
  entityType,
  title = "No documents uploaded.",
}: {
  body?: string;
  entityId?: string;
  entityType?: string;
  title?: string;
}) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [documents, setDocuments] = useState<AtlasDocument[]>([]);
  const [error, setError] = useState("");
  const [documentToRemove, setDocumentToRemove] = useState<AtlasDocument | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (!entityType || !entityId) return;
    let isMounted = true;
    listDocuments(entityType, entityId)
      .then((items) => {
        if (isMounted) setDocuments(items);
      })
      .catch((loadError: unknown) => {
        console.error("[Atlas Documents] Load failed", loadError);
        if (isMounted) setError("Unable to load documents.");
      });
    return () => {
      isMounted = false;
    };
  }, [entityType, entityId]);

  async function handleFiles(files: FileList | File[]) {
    if (!entityType || !entityId) return;
    const file = files[0];
    if (!file) return;
    setError("");
    setIsLoading(true);
    try {
      const uploaded = await uploadDocument(entityType, entityId, file);
      setDocuments((current) => [uploaded, ...current]);
    } catch (uploadError) {
      console.error("[Atlas Documents] Upload failed", uploadError);
      setError(uploadError instanceof Error ? uploadError.message : "Document upload failed.");
    } finally {
      setIsLoading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  async function handleRemoveDocument() {
    if (!documentToRemove) return;
    setError("");
    try {
      await removeDocument(documentToRemove.id);
      setDocuments((current) => current.filter((document) => document.id !== documentToRemove.id));
      setDocumentToRemove(null);
    } catch (removeError) {
      console.error("[Atlas Documents] Remove failed", removeError);
      setError(removeError instanceof Error ? removeError.message : "Document removal failed.");
    }
  }

  return (
    <div className="grid gap-4">
      <button
        className={`rounded-lg border border-dashed bg-background p-8 text-center transition hover:border-stone-400 hover:bg-stone-50 ${
          isDragging ? "border-stone-500 bg-stone-50" : "border-border"
        }`}
        disabled={isLoading || !entityType || !entityId}
        onClick={() => inputRef.current?.click()}
        onDragLeave={() => setIsDragging(false)}
        onDragOver={(event) => {
          event.preventDefault();
          setIsDragging(true);
        }}
        onDrop={(event) => {
          event.preventDefault();
          setIsDragging(false);
          void handleFiles(event.dataTransfer.files);
        }}
        type="button"
      >
        <Upload className="mx-auto size-8 text-muted-foreground" />
        <p className="mt-3 text-sm font-medium text-stone-950">
          {isLoading ? "Uploading document..." : title}
        </p>
        <p className="mt-1 text-sm text-muted-foreground">{body}</p>
        <input
          className="sr-only"
          onChange={(event) => {
            if (event.target.files) void handleFiles(event.target.files);
          }}
          ref={inputRef}
          type="file"
        />
      </button>
      {error ? <p className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p> : null}
      {documents.length > 0 ? (
        <div className="overflow-hidden rounded-lg border border-border bg-background">
          {documents.map((document) => (
            <div
              className="flex flex-col gap-3 border-b border-border px-4 py-3 last:border-b-0 sm:flex-row sm:items-center sm:justify-between"
              key={document.id}
            >
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-stone-950" title={document.file_name}>
                  {document.file_name}
                </p>
                <p className="text-xs text-muted-foreground">
                  {formatFileSize(document.size_bytes)} • Uploaded {new Intl.DateTimeFormat("en", { dateStyle: "medium" }).format(new Date(document.uploaded_at))}
                </p>
              </div>
              <div className="flex shrink-0 flex-wrap items-center gap-2">
                <Badge>{document.status}</Badge>
                <Button
                  asChild
                  size="sm"
                  type="button"
                  variant="outline"
                >
                  <a href={documentDownloadUrl(document)} rel="noreferrer" target="_blank">
                    <ExternalLink className="size-4" />
                    View
                  </a>
                </Button>
                <Button
                  onClick={() => setDocumentToRemove(document)}
                  size="sm"
                  type="button"
                  variant="outline"
                >
                  <Trash2 className="size-4" />
                  Remove
                </Button>
              </div>
            </div>
          ))}
        </div>
      ) : null}
      <AtlasConfirmationModal
        body={
          documentToRemove
            ? `${documentToRemove.file_name} will be removed from this record.`
            : "This document will be removed from this record."
        }
        confirmLabel="Remove Document"
        isOpen={documentToRemove !== null}
        onCancel={() => setDocumentToRemove(null)}
        onConfirm={handleRemoveDocument}
        title="Remove document?"
      />
    </div>
  );
}

function formatFileSize(size: number | null) {
  if (!size) return "Unknown size";
  if (size < 1024) return `${size} B`;
  if (size < 1024 * 1024) return `${(size / 1024).toFixed(1)} KB`;
  return `${(size / (1024 * 1024)).toFixed(1)} MB`;
}

export function AtlasTimeline({
  events,
}: {
  events: Array<{ detail: string; label: string; occurred_at: string }>;
}) {
  return (
    <AtlasDetailSection title="Activity">
      <div>
        {events.map((event, index) => (
          <div className="relative flex gap-3 pb-6 last:pb-0" key={`${event.label}-${event.occurred_at}`}>
            {index < events.length - 1 ? (
              <span className="absolute left-4 top-8 h-[calc(100%-2rem)] w-px bg-border" />
            ) : null}
            <span className="z-10 flex size-8 shrink-0 items-center justify-center rounded-md border border-border bg-background">
              <span className="size-2 rounded-full bg-stone-700" />
            </span>
            <div className="min-w-0">
              <p className="text-sm font-medium text-stone-950">{event.label}</p>
              <p className="mt-1 text-sm leading-6 text-stone-700">{event.detail}</p>
              <p className="mt-1 text-xs text-muted-foreground">
                {new Intl.DateTimeFormat("en", { dateStyle: "medium" }).format(new Date(event.occurred_at))}
              </p>
            </div>
          </div>
        ))}
      </div>
    </AtlasDetailSection>
  );
}

export function AtlasDrawer({
  children,
  footer,
  isOpen,
  onClose,
  title,
}: {
  children: ReactNode;
  footer: ReactNode;
  isOpen: boolean;
  onClose: () => void;
  title: string;
}) {
  if (!isOpen) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-50 bg-stone-950/30">
      <div className="ml-auto flex h-full w-full flex-col border-l border-border bg-card shadow-xl sm:min-w-[520px] lg:w-[44vw]">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-border bg-card px-5 py-4">
          <h2 className="text-lg font-semibold tracking-normal text-stone-950">{title}</h2>
          <Button aria-label="Close drawer" onClick={onClose} size="icon" type="button" variant="ghost">
            <X className="size-4" />
          </Button>
        </div>
        <div className="min-h-0 flex-1 overflow-y-auto p-5">{children}</div>
        <div className="sticky bottom-0 z-10 border-t border-border bg-card px-5 py-4">{footer}</div>
      </div>
    </div>
  );
}

export function AtlasConfirmationModal({
  body,
  confirmLabel,
  isOpen,
  onCancel,
  onConfirm,
  secondaryAction,
  title,
}: {
  body: string;
  confirmLabel: string;
  isOpen: boolean;
  onCancel: () => void;
  onConfirm: () => void | Promise<void>;
  secondaryAction?: { label: string; onClick: () => void };
  title: string;
}) {
  if (!isOpen) {
    return null;
  }

  return (
    <div className="fixed inset-0 z-[60] flex items-center justify-center bg-stone-950/30 px-4 py-8">
      <div className="w-full max-w-md rounded-lg border border-border bg-card p-5 shadow-xl">
        <h2 className="text-lg font-semibold tracking-normal text-stone-950">{title}</h2>
        <p className="mt-2 text-sm leading-6 text-stone-700">{body}</p>
        <div className="mt-5 flex flex-wrap justify-end gap-2">
          <Button onClick={onCancel} type="button" variant="ghost">
            Cancel
          </Button>
          {secondaryAction ? (
            <Button onClick={secondaryAction.onClick} type="button" variant="outline">
              {secondaryAction.label}
            </Button>
          ) : null}
          <Button onClick={() => void onConfirm()} type="button">
            {confirmLabel}
          </Button>
        </div>
      </div>
    </div>
  );
}
