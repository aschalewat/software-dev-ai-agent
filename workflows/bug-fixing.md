# Bug fixing workflow

Entry: `/fix-defects <finding ids | report | description>`.

1. Orchestrator: record each defect as a task; classify severity.
2. Unknown cause → `software-developer` or `testing-agent` runs `bug-investigation` (reproduce, root cause, RCA).
3. Orchestrator approves the remediation scope; design-changing fixes → `solution-architect` + human approval.
4. `software-developer` runs `bug-remediation`: failing regression test first, minimal fix, evidence.
5. `testing-agent`: re-run affected and regression suites (only failures re-run first, then the full relevant suite).
6. `code-review-agent`: independent re-review of the fix; `security-engineer` if the defect was security-related.
7. Orchestrator closes findings with evidence; updates gates G3–G6; documents the RCA.
