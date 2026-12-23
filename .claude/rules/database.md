---
paths:
  - "**/db/**"
  - "**/migration/**"
  - "**/migrations/**"
  - "docs/database/**"
  - "**/*.sql"
---
# Database design rules

- Design flow: requirements → conceptual ERD → logical model (3NF, denormalise only with evidence) → physical model → DDL.
- Every table: primary key, `created_at`/`updated_at`, explicit NOT NULL/UNIQUE/CHECK, foreign keys with deliberate ON DELETE behaviour.
- Index foreign keys and every documented query predicate; justify each index (write cost); no speculative indexes.
- Migrations are versioned, immutable once merged, forward-only with a documented rollback/compensation, and tested on a copy of realistic data.
- Never edit an applied migration; never run destructive DDL (`DROP`, `TRUNCATE`) without explicit human approval.
- Separate schema changes from data backfills; make large changes expand/contract (backwards compatible).
- PII: classify columns, minimise, encrypt at rest where required, define retention.
- Database access for agents is **read-only by default** (see `mcp/registry.yaml`).
