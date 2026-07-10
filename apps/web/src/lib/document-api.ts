import { apiUrl, atlasFetch, defaultCompanyId, defaultUserId } from "@/lib/api-client";

export type AtlasDocument = {
  content_type: string;
  entity_id: string;
  entity_type: string;
  file_name: string;
  id: string;
  size_bytes: number | null;
  status: string;
  download_url: string;
  uploaded_at: string;
  uploaded_by: string | null;
};

export async function listDocuments(entityType: string, entityId: string) {
  const params = new URLSearchParams({ entity_type: entityType, entity_id: entityId });
  return atlasFetch<AtlasDocument[]>(`/api/documents?${params.toString()}`);
}

export async function uploadDocument(entityType: string, entityId: string, file: File) {
  const formData = new FormData();
  formData.append("entity_type", entityType);
  formData.append("entity_id", entityId);
  formData.append("file", file);

  const response = await fetch(`${apiUrl}/api/documents`, {
    body: formData,
    headers: {
      "X-Company-Id": defaultCompanyId,
      "X-User-Id": defaultUserId,
    },
    method: "POST",
  });

  if (!response.ok) {
    let message = "Document upload failed";
    try {
      const payload = (await response.json()) as { detail?: unknown; error?: { message?: string } };
      message = payload.error?.message ?? (typeof payload.detail === "string" ? payload.detail : message);
    } catch {
      message = `Document upload failed with status ${response.status}`;
    }
    throw new Error(message);
  }

  return (await response.json()) as AtlasDocument;
}

export function documentDownloadUrl(document: AtlasDocument) {
  return `${apiUrl}${document.download_url}`;
}

export async function removeDocument(documentId: string) {
  await atlasFetch<null>(`/api/documents/${documentId}`, { method: "DELETE" });
}
