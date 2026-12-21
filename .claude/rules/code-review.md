# Code review rules

- Review is independent: the reviewer never reviews its own change and never edits code. Findings first; remediation is a separately delegated task.
- Severity: CRITICAL (exploitable / data loss / outage), HIGH (likely defect or serious weakness), MEDIUM, LOW, INFORMATIONAL.
- Every finding has: ID, severity, file:line, description, technical impact, evidence (quote/command), recommended remediation.
- Report only what you verified in the code; mark speculation as such. No finding without evidence.
- Check: correctness, security, error handling, transactions, concurrency, API contract, performance, tests, maintainability, duplication.
- Gate 6: CRITICAL resolved; HIGH resolved or formally accepted by a human with rationale.
