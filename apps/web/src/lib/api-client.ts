export type ApiSortOrder = "asc" | "desc";

export type ApiListParams = {
  archived?: boolean;
  page?: number;
  page_size?: number;
  search?: string;
  sort_by?: string;
  sort_order?: ApiSortOrder;
  status?: string;
};

export type ApiPage<T> = {
  items: T[];
  page: number;
  page_size: number;
  sort_by?: string | null;
  sort_order?: ApiSortOrder | null;
  total: number;
};

export type ApiErrorBody = {
  detail?: unknown;
  error?: {
    code: string;
    details?: unknown;
    message: string;
    request_id?: string | null;
    status_code: number;
  };
};

export class ApiClientError extends Error {
  code: string;
  details?: unknown;
  status: number;

  constructor(message: string, status: number, code = "request_failed", details?: unknown) {
    super(message);
    this.name = "ApiClientError";
    this.code = code;
    this.details = details;
    this.status = status;
  }
}

export const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";
export const defaultCompanyId =
  process.env.NEXT_PUBLIC_DEFAULT_COMPANY_ID ??
  "00000000-0000-4000-8000-000000000001";
export const defaultUserId =
  process.env.NEXT_PUBLIC_DEFAULT_USER_ID ??
  "00000000-0000-4000-8000-000000000002";

export async function atlasFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const url = `${apiUrl}${path}`;
  let response: Response;
  try {
    response = await fetch(url, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        "X-Company-Id": defaultCompanyId,
        "X-User-Id": defaultUserId,
        ...init.headers,
      },
    });
  } catch (error) {
    console.error("[Atlas API] Network request failed", {
      method: init.method ?? "GET",
      url,
      error,
    });
    throw new ApiClientError(
      `Unable to reach Atlas API at ${apiUrl}. Confirm the backend is running.`,
      0,
      "network_error",
      error,
    );
  }

  if (!response.ok) {
    const apiError = await toApiError(response);
    console.error("[Atlas API] Request failed", {
      method: init.method ?? "GET",
      url,
      status: response.status,
      code: apiError.code,
      message: apiError.message,
      details: apiError.details,
    });
    throw apiError;
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export function buildListQuery(params: ApiListParams = {}) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === undefined || value === null || value === "") continue;
    query.set(key, String(value));
  }
  return query.toString();
}

export const atlasApi = {
  archive: <T>(resource: string, id: string) =>
    atlasFetch<T>(`/api/${resource}/${id}/archive`, { method: "POST" }),
  cancel: <T>(resource: string, id: string) =>
    atlasFetch<T>(`/api/${resource}/${id}/cancel`, { method: "POST" }),
  create: <T, TBody>(resource: string, body: TBody) =>
    atlasFetch<T>(`/api/${resource}`, { body: JSON.stringify(body), method: "POST" }),
  detail: <T>(resource: string, id: string) => atlasFetch<T>(`/api/${resource}/${id}`),
  list: <T>(resource: string, params: ApiListParams = {}) => {
    const query = buildListQuery(params);
    return atlasFetch<ApiPage<T>>(`/api/${resource}${query ? `?${query}` : ""}`);
  },
  patch: <T, TBody>(resource: string, id: string, body: TBody) =>
    atlasFetch<T>(`/api/${resource}/${id}`, { body: JSON.stringify(body), method: "PATCH" }),
  restore: <T>(resource: string, id: string) =>
    atlasFetch<T>(`/api/${resource}/${id}/restore`, { method: "POST" }),
};

async function toApiError(response: Response) {
  let body: ApiErrorBody | null = null;
  try {
    body = (await response.json()) as ApiErrorBody;
  } catch {
    body = null;
  }
  const message =
    body?.error?.message ??
    (typeof body?.detail === "string" ? body.detail : null) ??
    `Request failed with status ${response.status}`;
  return new ApiClientError(
    message,
    response.status,
    body?.error?.code ?? "request_failed",
    body?.error?.details ?? body?.detail,
  );
}
