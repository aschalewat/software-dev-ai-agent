# Architecture rules

- Approved architecture (`docs/architecture/`) and ADRs (`docs/adr/`) are authoritative. Developers do not silently deviate: propose a change, record an ADR, obtain approval.
- Every significant decision (technology, pattern, boundary, data store, auth model) gets an ADR from `templates/adr/adr.md`.
- Prefer a modular monolith until scale or team boundaries justify services. Justify microservices in an ADR.
- Dependencies point inward: presentation → application → domain; infrastructure implements domain ports.
- Design every external call for timeout, retry with backoff, idempotency and failure isolation.
- Document: context, containers, components, deployment, data flow, trust boundaries (Mermaid diagrams).
- Non-functional requirements (availability, latency, security, compliance) must trace to design elements.
