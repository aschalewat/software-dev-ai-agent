# Feature development workflow

Entry: `/implement-feature <feature or story id>`. Preconditions: design exists (`/design-software` first otherwise), feature branch, clean tree.

1. Orchestrator: `project-discovery` (if `.sdlc/` missing), create tasks via `implementation-planning`.
2. `business-analyst`: update requirements/stories/acceptance criteria for the feature (Gate G1 for the delta).
3. `solution-architect` / `database-architect` / `api-architect`: only if the feature changes architecture, schema or contract (ADR for significant changes).
4. `software-developer`: implement with unit tests (`software-development`).
5. `testing-agent`: integration/API tests (`integration-test-generation`, `api-testing`); real execution, evidence recorded (G4).
6. In parallel: `code-review-agent`, `security-engineer`, `performance-engineer` (`code-review`, `security-audit`, `performance-review`) (G5, G6).
7. `software-developer`: remediate approved findings (`bug-remediation`); repeat 5–6.
8. `documentation-agent`: update docs/CHANGELOG.
9. `qa-agent`: verify acceptance criteria. Result: branch ready for a human to open/merge a pull request (agents never merge or push to protected branches).
