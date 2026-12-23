---
paths:
  - "**/test/**"
  - "**/tests/**"
  - "**/*Test.java"
  - "**/*Tests.java"
  - "**/*IT.java"
  - "**/*.test.*"
  - "**/*.spec.*"
  - "**/test_*.py"
---
# Testing rules

- Test pyramid: many fast unit tests, fewer integration tests (real dependencies via Testcontainers or equivalent), few E2E tests.
- Arrange–Act–Assert; one behaviour per test; descriptive names; deterministic (no sleeps, no wall-clock, no network, no shared state).
- Cover happy path, negative, boundary and error paths; each acceptance criterion maps to ≥1 test (record in the traceability matrix).
- Never weaken, skip, delete or `@Disabled` a test to get green. A failing test is a finding.
- Mock only at architectural boundaries; do not mock the system under test.
- Coverage thresholds come from `config/quality-gates/default.json`; report the measured value from the tool, never an estimate.
- Test evidence = the real command, exit code and output tail, saved with `scripts/sdlc evidence`. If tests could not run, say **NOT EXECUTED**.
