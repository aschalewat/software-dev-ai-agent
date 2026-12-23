# Code review workflow

Entry: `/review-code [base-ref | paths]`.

1. Orchestrator determines scope (diff vs base) and confirms the reviewer is independent of the author.
2. `code-review-agent` performs `code-review` → `docs/reviews/review-*.md` (findings only, no code edits).
3. Optionally in parallel: `security-engineer` (`security-audit`) and `performance-engineer` (`performance-review`).
4. Orchestrator verifies a sample of findings, de-duplicates, resolves conflicts, publishes the consolidated list.
5. Human decides which findings to remediate; remediation is a separate delegated task (`/fix-defects`).
6. Gate G6: CRITICAL resolved; HIGH resolved or formally accepted (`scripts/sdlc gate waive` by a human with rationale).
