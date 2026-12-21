# Logging and observability rules

- Structured logs (JSON in production) via the platform logger (SLF4J/Logback, `logging`, pino); no `System.out`/`print` in production code.
- Levels: ERROR (needs action), WARN (degraded), INFO (business events), DEBUG (diagnostics, off in prod).
- Include correlation/trace ID on every entry; propagate across calls.
- Never log secrets, tokens, passwords, full card/PII data; mask identifiers.
- Log an exception once, at the boundary that handles it, with stack trace; do not log-and-rethrow.
- Expose health, readiness and RED metrics (rate, errors, duration); define alerts for SLOs.
