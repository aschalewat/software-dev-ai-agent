---
paths:
  - "**/*.sql"
---
# SQL rules

- Parameterised queries only; never concatenate user input into SQL.
- Explicit column lists (no `SELECT *` outside ad-hoc exploration); explicit JOIN syntax.
- Lowercase snake_case identifiers; singular or plural table naming consistent per project; constraint names explicit (`pk_`, `fk_`, `uq_`, `ck_`, `idx_`).
- Wrap multi-statement scripts in transactions where the engine supports transactional DDL (PostgreSQL does).
- Use `EXPLAIN (ANALYZE, BUFFERS)` on a representative dataset before claiming a query is optimised.
- No destructive statement without a `WHERE` clause reviewed by a human.
