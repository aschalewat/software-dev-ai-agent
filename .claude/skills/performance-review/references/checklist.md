# Performance review checklist
- **Data access:** N+1 (log SQL counts), missing/unused indexes, `SELECT *`, unbounded `findAll`, pagination with OFFSET on large tables, long transactions, lock contention, pool size vs DB limits.
- **API:** payload size, compression, serialisation cost, chatty clients, sync calls that could be async, timeouts/retries/backoff, rate limiting.
- **Caching:** what is cacheable, key design, TTL, invalidation, stampede protection, cache-failure fallback.
- **Concurrency:** thread pools sized, blocking calls on event loops, synchronized hot paths, virtual threads suitability, back-pressure.
- **Memory/GC:** large collections, string concatenation in loops, leaks (static maps, listeners), JVM container flags.
- **Scalability:** stateless services, session handling, horizontal scaling blockers, queue-based load levelling, DB read replicas.
- **Measurement:** method, tool, dataset size, warm-up, environment, p50/p95/p99, error rate. Mark NOT MEASURED otherwise.
