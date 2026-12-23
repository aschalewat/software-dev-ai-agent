# Performance rules

- Measure before optimising; report real measurements with method, dataset and environment. Never invent numbers.
- Define budgets (p95 latency, throughput, memory) from non-functional requirements.
- Database first: missing indexes, N+1, unbounded result sets, chatty transactions, pool sizing.
- Caching needs an explicit invalidation strategy, TTL and failure behaviour.
- Bound everything: pagination, queue sizes, thread/connection pools, timeouts.
- Concurrency: identify shared mutable state, lock contention, and idempotency of retried work.
- Provide load/stress test recommendations with realistic scenarios (k6, Gatling, JMeter, Locust).
