# Agents guide

All agents live in `.claude/agents/` (native discovery). Frontmatter fields used: `name`, `description`, `tools`, `model`,
`maxTurns`, `skills`, `hooks` (verified against the sub-agents reference). `color`/`experimental` are not used.
Models are aliases (`opus`, `sonnet`, `inherit`) so you can change them in one line; set `CLAUDE_CODE_SUBAGENT_MODEL` to force one model for all subagents.

## Inventory
| Agent | Model | Tools | Write scope (enforced by `pretool_path_scope.py`) |
| :- | :- | :- | :- |
| `api-architect` | sonnet | Read, Grep, Glob, Write, Edit, Bash | `docs/api/`, `api/`, `src/main/resources/openapi/` |
| `business-analyst` | sonnet | Read, Grep, Glob, Write, Edit, Bash | `docs/requirements/` |
| `code-review-agent` | opus | Read, Grep, Glob, Write, Bash | `docs/reviews/` |
| `database-architect` | opus | Read, Grep, Glob, Write, Edit, Bash | `docs/database/`, `db/`, `src/main/resources/db/`, `migrations/` |
| `devops-engineer` | sonnet | Read, Grep, Glob, Write, Edit, Bash | `.github/`, `.gitlab-ci.yml`, `Dockerfile`, `docker-compose`, `deploy/`, `infra/`, `ci/`, `docker/`, `docs/operations/`, `config/environments/` |
| `documentation-agent` | sonnet | Read, Grep, Glob, Write, Edit, Bash | `docs/`, `README.md`, `CHANGELOG.md`, `CONTRIBUTING.md` |
| `performance-engineer` | sonnet | Read, Grep, Glob, Write, Bash | `docs/performance/` |
| `qa-agent` | opus | Read, Grep, Glob, Write, Bash | `docs/qa/` |
| `security-engineer` | opus | Read, Grep, Glob, Write, Bash | `docs/security/` |
| `software-developer` | sonnet | Read, Grep, Glob, Write, Edit, Bash, Skill | unrestricted (guarded by global hooks) |
| `software-engineering-orchestrator` | inherit | Agent(12 specialists), Read, Grep, Glob, Write, Edit, Bash, Skill, AskUserQuestion, TaskCreate, TaskUpdate, TaskList, TaskGet | `docs/reports/`, `docs/adr/` |
| `solution-architect` | opus | Read, Grep, Glob, Write, Edit, Bash | `docs/architecture/`, `docs/adr/` |
| `testing-agent` | sonnet | Read, Grep, Glob, Write, Edit, Bash | `docs/testing/`, `src/test/`, `test/`, `tests/`, `e2e/` |

## Responsibilities and deliverables
| Agent | Responsibilities | Main deliverables |
| :- | :- | :- |
| `software-engineering-orchestrator` | intake, classification, task graph, delegation, parallelism, verification, conflict resolution, gates, human approvals, final report | `.sdlc/` ledger, `docs/reports/*`, `docs/adr/*` |
| `business-analyst` | elicitation, process analysis, FR/NFR, stories, acceptance criteria, business rules, traceability, ambiguity detection | `docs/requirements/*` |
| `solution-architect` | HLD/LLD, ADRs, component/deployment/integration/security architecture, scalability, technology selection | `docs/architecture/*`, `docs/adr/*` |
| `database-architect` | data requirements, ERD, normalisation, physical design, indexes, constraints, SQL, migrations, data security | `docs/database/*`, migrations |
| `api-architect` | REST design, status codes, schemas, errors, auth, versioning, OpenAPI, contract validation | `docs/api/*` |
| `software-developer` | implement approved design, standards, error handling, logging, security controls, unit tests, remediation | code, tests, evidence |
| `testing-agent` | strategy, unit/integration/API/E2E/regression/negative/boundary tests, real execution, coverage, defects | `docs/testing/*`, tests, evidence |
| `code-review-agent` | independent review, severity-classified findings with evidence; never edits code | `docs/reviews/*` |
| `security-engineer` | OWASP, threat model, authN/Z, injection/XSS/CSRF, secrets, dependencies, container security | `docs/security/*` |
| `performance-engineer` | performance, queries, caching, concurrency, memory, scalability, load-test plan | `docs/performance/*` |
| `devops-engineer` | build, CI/CD, Docker, environments, deployment scripts, monitoring, release prep, rollback | pipelines, Dockerfile, `docs/operations/*` |
| `documentation-agent` | architecture/API/DB/install/config/troubleshooting docs, runbooks, release notes | `docs/**`, README, CHANGELOG |
| `qa-agent` | verify deliverables, acceptance criteria, traceability, test evidence, gates; final quality assessment | `docs/qa/*` |

## Interaction and delegation rules
- Only the orchestrator delegates; specialists have no `Agent` tool, so the hierarchy has exactly two levels.
- Independence: `code-review-agent` has no `Edit` tool and may write only under `docs/reviews/`; remediation is a separate task for `software-developer`.
- Developer vs architecture: changes to approved design come back as `REQUIRES_APPROVAL` with a proposal; the orchestrator records an ADR and asks the human.
- Conflicting recommendations (e.g. performance vs security) are resolved by ADR or human decision, never silently.
- Failures/timeouts/partial outputs: one re-brief, then `FAILED` and escalation (see the orchestrator definition, section 8).
- The orchestrator never trusts a specialist's summary: it reads deliverables and checks evidence before `COMPLETED`.

## Running the orchestrator
`claude --agent software-engineering-orchestrator` (or set `"agent"` in `.claude/settings.local.json`, see the example file).
Slash commands such as `/build-software` also work from a normal session: that session then acts as coordinator for the command.
