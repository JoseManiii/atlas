# APS-001: Atlas Persistence Framework

Atlas modules should persist data through one consistent backend and frontend pattern. Sprint 7 establishes the reusable foundation without converting existing modules yet.

## Backend Structure

New CRUD-capable modules should use:

- `app/models/{resource}.py` for SQLAlchemy models.
- `app/schemas/{resource}.py` for request and response schemas.
- `app/repositories/{resource}.py` for database queries.
- `app/services/{resource}.py` for business rules and transactions.
- `app/api/{resource}.py` for route wiring only.

Reusable primitives:

- `app/schemas/persistence.py`
- `app/repositories/persistence.py`
- `app/services/persistence.py`
- `app/core/errors.py`

Controllers should validate transport concerns, call services, and return schemas. Business logic belongs in services.

## Model Conventions

Business entities use UUID primary keys and company scoping where applicable.

Master records should support:

- `company_id`
- `created_at`
- `updated_at`
- `created_by`
- `updated_by`
- `deleted_at`
- `status`, including `archived`

Transactional records should use explicit status transitions rather than deletion. Examples include purchase orders, sales orders, transfers, receipts, and adjustments.

## Endpoint Naming

Future normalized endpoints use the `/api/{resource}` pattern:

- `GET /api/{resource}` lists records.
- `GET /api/{resource}/{id}` gets a detail record.
- `POST /api/{resource}` creates a record.
- `PATCH /api/{resource}/{id}` updates a record.
- `POST /api/{resource}/{id}/archive` archives a master record.
- `POST /api/{resource}/{id}/restore` restores a master record.
- `POST /api/{resource}/{id}/cancel` cancels a transaction.

Existing routes remain supported until each module is intentionally migrated.

## Query Conventions

List endpoints should accept:

- `search`
- `status`
- `archived`
- `page`
- `page_size`
- `sort_by`
- `sort_order`

Responses should use `Page[T]`:

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 25,
  "sort_by": "updated_at",
  "sort_order": "desc"
}
```

## Error Handling

Services should raise `AtlasError` for domain failures. Existing `HTTPException` responses are wrapped with an Atlas error envelope while preserving the existing `detail` field:

```json
{
  "detail": "Vendor not found",
  "error": {
    "code": "not_found",
    "message": "Vendor not found",
    "status_code": 404
  }
}
```

Common codes:

- `not_found`
- `validation_error`
- `conflict`
- `unauthorized`
- `forbidden`
- `request_failed`

## Archive And Cancel

Master records are archived, not deleted. Archive sets `status = archived` and `deleted_at`.

Restore clears `deleted_at` and returns the record to `active` unless the service defines a different restoration status.

Transactional records are cancelled, not archived. Services must define valid status transitions. Invalid transitions return `409 conflict`.

## Frontend Pattern

Future modules should use:

- `src/lib/api-client.ts` for HTTP calls, errors, list query building, and normalized CRUD endpoints.
- `src/hooks/use-crud-resource.ts` for list loading, errors, refresh, and refresh-after-mutation behavior.
- `src/components/async-state.tsx` for loading, error, and empty states.
- `src/components/toast-provider.tsx` and `useAtlasToast()` for success/error mutation feedback.

Module API files can still provide domain-specific helpers, but they should call `atlasFetch` or `atlasApi` instead of creating another `safeFetch`.

## Migration Guidance

Do not convert every module casually. Convert a module when actively working on it:

1. Add or update backend schemas around `ListQuery` and `Page[T]`.
2. Move data access into a repository.
3. Keep business rules in a service.
4. Add normalized `/api/{resource}` routes while preserving existing routes if needed.
5. Update the frontend module API to use `atlasFetch`.
6. Replace local loading/error/toast patterns with shared components.
7. Keep mock fallback data only where the module still needs offline demos.
