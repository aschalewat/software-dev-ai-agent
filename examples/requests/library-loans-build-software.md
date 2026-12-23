# Example: build an application end to end
Use with `claude --agent software-engineering-orchestrator`. See `docs/getting-started/first-run.md` for the annotated walkthrough.

```text
/build-software Library Loans REST service — Java 17, Spring Boot 3, PostgreSQL, Flyway, Maven, Docker.
Members borrow up to 5 books for 21 days, one renewal unless reserved, fines 0.25/day capped at the book price.
Librarians manage books and see overdue reports. NFR: p95 < 300 ms at 100 rps, OAuth2, audit trail.
Do not deploy or push anything.
```
