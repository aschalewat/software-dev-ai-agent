# Complete SDLC workflow

Entry: `/build-software <requirements>` or `claude --agent software-engineering-orchestrator`. Orchestrator = `software-engineering-orchestrator`.
Conventions: **Agent:** names are subagent files in `.claude/agents/`; **Skill:** names are directories in `.claude/skills/`; **Gate:** ids come from `config/quality-gates/default.json`.

```mermaid
sequenceDiagram
    participant H as Human
    participant O as Orchestrator
    participant BA as business-analyst
    participant SA as solution-architect
    participant DB as database-architect
    participant API as api-architect
    participant DEV as software-developer
    participant T as testing-agent
    participant R as code-review-agent
    participant S as security-engineer
    participant P as performance-engineer
    participant D as documentation-agent
    participant Q as qa-agent
    participant OPS as devops-engineer
    H->>O: request
    O->>O: discover, classify, plan task graph
    O->>BA: requirements (T-001)
    BA-->>O: deliverables + STATUS
    O->>O: verify, Gate G1
    O->>SA: architecture + ADRs
    par parallel (disjoint files)
        O->>DB: database design
        O->>API: OpenAPI contract
    end
    O->>R: independent design review
    O->>S: threat model
    O->>O: Gate G2
    O->>DEV: implement per module
    O->>T: tests (real execution)
    par read-mostly reviews
        O->>R: code review
        O->>S: security assessment
        O->>P: performance assessment
    end
    O->>DEV: remediate approved findings
    O->>T: re-test
    O->>R: re-review
    O->>D: documentation
    O->>OPS: pipeline, deployment, rollback
    O->>Q: verification
    O->>H: release recommendation, human approves G7
    O->>H: final report
```

## Phases

| #   | Phase                   | Agent(s)                                                           | Skill(s)                                                                                   | Output                                                                      | Gate           |
| --- | ----------------------- | ------------------------------------------------------------------ | ------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------- | -------------- |
| 1   | Discovery               | orchestrator                                                       | `project-discovery`                                                                        | `docs/reports/project-discovery.md`, commands in `.sdlc/state/project.json` | —              |
| 2   | Requirements            | `business-analyst`                                                 | `requirements-analysis`, `create-user-stories`                                             | `docs/requirements/*`                                                       | G1             |
| 3   | Architecture            | `solution-architect`, then `database-architect` ∥ `api-architect`  | `architecture-design`, `database-design`, `generate-erd`, `api-design`, `generate-openapi` | `docs/architecture`, `docs/adr`, `docs/database`, `docs/api`                | —              |
| 4   | Design review           | `code-review-agent`, `security-engineer`                           | `code-review`, `security-audit`                                                            | `docs/reviews/design-review.md`, threat model                               | G2             |
| 5   | Implementation planning | orchestrator                                                       | `implementation-planning`                                                                  | task graph in `.sdlc/tasks/`                                                | —              |
| 6   | Development             | `software-developer` (per module)                                  | `software-development`                                                                     | code + unit tests                                                           | G3             |
| 7   | Testing                 | `testing-agent`                                                    | `unit-test-generation`, `integration-test-generation`, `api-testing`                       | tests, evidence in `.sdlc/evidence/`                                        | G4             |
| 8   | Independent review      | `code-review-agent` ∥ `security-engineer` ∥ `performance-engineer` | `code-review`, `security-audit`, `dependency-audit`, `performance-review`                  | reports                                                                     | G5, G6         |
| 9   | Remediation             | `software-developer`, then repeat 7–8                              | `bug-remediation`                                                                          | fixes + regression tests                                                    | re-check G3–G6 |
| 10  | Documentation           | `documentation-agent`                                              | `documentation-generation`                                                                 | README, docs, release notes                                                 | —              |
| 11  | Release readiness       | `qa-agent`, `devops-engineer`                                      | `release-readiness`, `docker-build`, `cicd-generation`                                     | QA report, pipeline, rollback plan                                          | G7 (human)     |
| 12  | Final report            | orchestrator                                                       | `production-readiness`                                                                     | `docs/reports/final-report-<date>.md`                                       | all            |

## Rules

- Parallel only when dependencies are satisfied and write sets are disjoint; otherwise serialise or isolate with worktrees.
- The orchestrator verifies every deliverable before `COMPLETED` (`scripts/sdlc task update` refuses missing deliverables).
- A failed mandatory gate blocks progress; `scripts/sdlc gate check` exits non-zero. Human approval for G7 only.
- Material changes to approved requirements/architecture → ADR + human approval.
- Each phase ends with: validate deliverables · report completed/outstanding · fix problems before proceeding.
