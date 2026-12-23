# Review checklist

- **Correctness:** off-by-one, null/empty handling, time zones, rounding (BigDecimal), idempotency, state transitions, equals/hashCode.
- **Security:** authN/authZ on every path, injection, output encoding, SSRF, path traversal, deserialisation, secrets, logging of PII.
- **Exceptions:** swallowed/over-broad catch, lost cause, leaking internals, retry on non-idempotent calls, resource leaks.
- **Transactions:** boundary location, propagation, rollback rules, remote calls inside transactions, lazy-loading outside session.
- **Concurrency:** shared mutable state, check-then-act, locking order, thread-safety of caches/singletons.
- **API contract:** status codes, schemas, backward compatibility, validation, pagination limits, versioning.
- **Performance:** N+1, unbounded results, missing indexes, blocking I/O, excessive allocation, chatty calls.
- **Tests:** new behaviour covered? negative/boundary? deterministic? assertions meaningful? mocks only at boundaries?
- **Maintainability:** duplication, size/complexity, naming, layering violations, dead code, TODOs, docs.
- **Standards:** `.claude/rules/*`, active technology profile, ADR compliance.
