"use client";

import { useCallback, useEffect, useState } from "react";

import { type ApiListParams, type ApiPage, atlasApi } from "@/lib/api-client";

type AsyncStatus = "idle" | "loading" | "success" | "error";

export function useCrudResource<T>(resource: string, params: ApiListParams = {}) {
  const [data, setData] = useState<ApiPage<T> | null>(null);
  const [error, setError] = useState<Error | null>(null);
  const [status, setStatus] = useState<AsyncStatus>("idle");

  const refresh = useCallback(async () => {
    setStatus("loading");
    setError(null);
    try {
      const response = await atlasApi.list<T>(resource, params);
      setData(response);
      setStatus("success");
      return response;
    } catch (caught) {
      const nextError = caught instanceof Error ? caught : new Error("Request failed");
      setError(nextError);
      setStatus("error");
      return null;
    }
  }, [params, resource]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function mutate<TResponse>(operation: () => Promise<TResponse>) {
    const response = await operation();
    await refresh();
    return response;
  }

  return {
    data,
    error,
    isError: status === "error",
    isLoading: status === "idle" || status === "loading",
    isSuccess: status === "success",
    mutate,
    refresh,
    status,
  };
}
