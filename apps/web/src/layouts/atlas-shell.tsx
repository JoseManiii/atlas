"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  Building2,
  CalendarDays,
  Package,
  Settings,
  ShoppingCart,
  Truck,
  Users,
  Warehouse,
  type LucideIcon,
} from "lucide-react";
import type { ReactNode } from "react";

type NavigationItem = {
  href: string;
  icon: LucideIcon;
  label: string;
  startsWith?: string;
};

const navigationItems: NavigationItem[] = [
  { href: "/", icon: CalendarDays, label: "Dashboard" },
  { href: "/vendors", icon: Building2, label: "Vendors", startsWith: "/vendors" },
  { href: "/products", icon: Package, label: "Products", startsWith: "/products" },
  { href: "/purchase-orders", icon: Truck, label: "Purchase Orders", startsWith: "/purchase-orders" },
  { href: "/inventory", icon: Warehouse, label: "Inventory", startsWith: "/inventory" },
  { href: "/customers", icon: Users, label: "Customers", startsWith: "/customers" },
  { href: "/sales-orders", icon: ShoppingCart, label: "Sales Orders", startsWith: "/sales-orders" },
  { href: "/shipping", icon: Truck, label: "Shipping", startsWith: "/shipping" },
  { href: "/settings", icon: Settings, label: "Settings", startsWith: "/settings" },
];

export function AtlasShell({ children }: { children: ReactNode }) {
  return (
    <main className="min-h-screen bg-[#f7f5f0] text-foreground">
      <div className="mx-auto flex min-h-screen w-full max-w-[1440px] flex-col">
        <WorkspaceHeader />
        <div className="grid flex-1 lg:grid-cols-[248px_minmax(0,1fr)]">
          <aside className="hidden border-r border-stone-200 bg-white/70 px-4 py-5 lg:block">
            <GlobalNavigation />
          </aside>
          <section className="min-w-0 px-4 py-4 sm:px-6 lg:px-8">{children}</section>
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
            <p className="truncate text-xs text-muted-foreground">Operations Workspace</p>
          </div>
        </div>

      </div>
      <div className="border-t border-stone-200 px-4 py-2 lg:hidden">
        <GlobalNavigation isCompact />
      </div>
    </header>
  );
}

function GlobalNavigation({ isCompact = false }: { isCompact?: boolean }) {
  const pathname = usePathname() ?? "";

  return (
    <nav className={isCompact ? "flex gap-1 overflow-x-auto" : "space-y-1"}>
      {navigationItems.map((item) => {
        const Icon = item.icon;
        const isActive =
          item.href === "/"
            ? pathname === "/"
            : item.startsWith
              ? pathname.startsWith(item.startsWith)
              : false;

        return (
          <Link
            aria-disabled={item.href === "#" ? "true" : undefined}
            className={`flex h-10 shrink-0 items-center gap-3 rounded-md px-3 text-sm font-medium transition ${
              isActive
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
