"use client";

import { createContext, useContext, useMemo, useState } from "react";
import type { ReactNode } from "react";

type ToastTone = "success" | "error" | "neutral";

type Toast = {
  id: string;
  message: string;
  tone: ToastTone;
};

type ToastContextValue = {
  error: (message: string) => void;
  success: (message: string) => void;
  toast: (message: string, tone?: ToastTone) => void;
};

const ToastContext = createContext<ToastContextValue | null>(null);

export function AtlasToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);

  const value = useMemo<ToastContextValue>(() => {
    function push(message: string, tone: ToastTone = "neutral") {
      const id = crypto.randomUUID();
      setToasts((current) => [...current, { id, message, tone }]);
      window.setTimeout(() => {
        setToasts((current) => current.filter((toast) => toast.id !== id));
      }, 3200);
    }
    return {
      error: (message) => push(message, "error"),
      success: (message) => push(message, "success"),
      toast: push,
    };
  }, []);

  return (
    <ToastContext.Provider value={value}>
      {children}
      <div className="fixed bottom-4 right-4 z-[70] grid gap-2">
        {toasts.map((toast) => (
          <div
            className={`rounded-lg border px-4 py-3 text-sm font-medium shadow-lg ${
              toast.tone === "error"
                ? "border-red-200 bg-red-50 text-red-900"
                : toast.tone === "success"
                  ? "border-emerald-200 bg-emerald-50 text-emerald-950"
                  : "border-border bg-card text-stone-950"
            }`}
            key={toast.id}
            role="status"
          >
            {toast.message}
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export function useAtlasToast() {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error("useAtlasToast must be used inside AtlasToastProvider");
  }
  return context;
}
