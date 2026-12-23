# Exception handling rules

- Fail fast on invalid state; catch only what you can handle; never empty `catch`; never catch `Throwable`/bare `except`.
- Preserve the cause when wrapping; translate low-level errors into domain errors at module boundaries.
- Distinguish client errors (4xx, no retry) from server errors (5xx, retry with backoff for idempotent calls).
- One central error-to-response mapper; responses never expose internals or stack traces.
- Release resources deterministically (try-with-resources, `finally`, context managers).
- Transactions roll back on unexpected errors; define explicit rollback rules for checked exceptions.
