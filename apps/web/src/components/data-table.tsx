"use client";

import { useRouter } from "next/navigation";
import type { ReactNode } from "react";

import { cn } from "@/lib/utils";

export type DataTableColumn = {
  align?: "left" | "right";
  className?: string;
  key: string;
  label: string;
};

export type DataTableCell = {
  className?: string;
  contentClassName?: string;
  content: ReactNode;
  title?: string;
};

export type DataTableRow = {
  cells: Record<string, DataTableCell | ReactNode>;
  href: string;
  id: string;
};

export function DataTable({
  columns,
  emptyMessage,
  rows,
}: {
  columns: DataTableColumn[];
  emptyMessage: string;
  rows: DataTableRow[];
}) {
  const router = useRouter();

  if (rows.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-border bg-background p-8 text-center text-sm text-muted-foreground">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="overflow-hidden">
      <table className="w-full table-fixed border-separate border-spacing-y-3 text-left text-sm">
        <thead>
          <tr>
            {columns.map((column) => (
              <th
                className={cn(
                  "px-4 pb-1 text-xs font-medium uppercase tracking-normal text-muted-foreground",
                  column.align === "right" && "text-right",
                  column.className,
                )}
                key={column.key}
                scope="col"
              >
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              aria-label="View row details"
              className="h-[76px] cursor-pointer rounded-lg bg-background transition hover:bg-stone-50 focus:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
              key={row.id}
              onClick={() => router.push(row.href)}
              onKeyDown={(event) => {
                if (event.key === "Enter" || event.key === " ") {
                  event.preventDefault();
                  router.push(row.href);
                }
              }}
              role="link"
              tabIndex={0}
            >
              {columns.map((column, index) => {
                const cell = normalizeCell(row.cells[column.key]);
                return (
                  <td
                    className={cn(
                      "border-y border-border px-4 py-3 align-middle first:rounded-l-lg first:border-l last:rounded-r-lg last:border-r",
                      column.align === "right" && "text-right tabular-nums",
                      column.className,
                      cell.className,
                    )}
                    key={column.key}
                    title={cell.title}
                  >
                    <div
                      className={cn(
                        "min-w-0 truncate leading-5 text-stone-700",
                        index === 0 && "font-medium text-stone-950",
                        cell.contentClassName,
                      )}
                    >
                      {cell.content}
                    </div>
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function normalizeCell(cell: DataTableCell | ReactNode): DataTableCell {
  if (
    typeof cell === "object" &&
    cell !== null &&
    "content" in cell
  ) {
    return cell as DataTableCell;
  }

  return { content: cell };
}
