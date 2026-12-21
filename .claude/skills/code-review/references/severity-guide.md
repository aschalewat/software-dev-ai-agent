# Severity guide

| Severity | Meaning | Examples | Gate 6 rule |
| :- | :- | :- | :- |
| CRITICAL | Exploitable now, data loss/corruption, outage, auth bypass | SQL injection on public endpoint, missing authZ on admin API, destructive migration without guard | Must be resolved |
| HIGH | Likely defect or serious weakness with realistic trigger | Race condition on money transfer, unbounded query on hot path, swallowed exception hiding failures | Resolve or human-accepted with rationale |
| MEDIUM | Real but limited impact or needs unusual conditions | Missing index on moderate table, weak validation, inconsistent error mapping | Plan fix |
| LOW | Minor defect or maintainability cost | Duplication, unclear naming, missing log context | Optional |
| INFORMATIONAL | Observation, praise, suggestion | Alternative design, doc gap | None |

When unsure between two levels choose the higher one and state the uncertainty. Severity is about impact × likelihood, not effort to fix.
