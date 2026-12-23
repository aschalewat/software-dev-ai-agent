---
paths:
  - "**/openapi*.{yml,yaml,json}"
  - "docs/api/**"
  - "api/**"
  - "**/*Controller*.java"
  - "**/routes/**"
---
# REST API rules

- Resource-oriented plural nouns (`/orders/{id}`); no verbs in paths; max two nesting levels.
- Methods: GET safe/idempotent, POST create (201 + `Location`), PUT replace, PATCH partial, DELETE (204). 
- Status codes: 200, 201, 202, 204, 400, 401, 403, 404, 409, 415, 422, 429, 500, 503. Never 200 with an error body.
- Errors use RFC 9457 `application/problem+json` with stable machine-readable `type`/`code`; never leak stack traces.
- Version in the URL (`/v1`) or header, documented; additive changes only within a version; deprecate with `Deprecation`/`Sunset` headers.
- Collections: pagination (cursor preferred), sorting, filtering with documented limits; consistent envelope.
- Idempotency-Key for unsafe retried operations; ETag/If-Match for optimistic concurrency.
- Contract-first: OpenAPI 3.1 is the source of truth; every operation has operationId, schemas, examples, security requirements and all error responses.
- AuthN/AuthZ on every operation (OAuth2/OIDC bearer); document scopes. Validate request schema server-side.
