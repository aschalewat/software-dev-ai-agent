# First run and example end-to-end request

## 1. Start
```bash
python3 scripts/validate-framework && python3 scripts/health-check
claude --agent software-engineering-orchestrator
```

## 2. Build an application from requirements through review
Paste (or use `/build-software` with the text):

```text
/build-software Build a "Library Loans" REST service.
Stack: Java 17, Spring Boot 3, PostgreSQL, Flyway, Maven, Docker.
Requirements: members can borrow up to 5 books; loans last 21 days; one renewal if nobody reserved the book;
overdue loans accrue a fine of 0.25 per day capped at the book price; librarians can add books and see overdue reports.
NFR: p95 < 300 ms at 100 rps; OAuth2 resource server; audit trail of loan changes.
Deliver: requirements, architecture + ADRs, ERD + migrations, OpenAPI, implementation, tests with real execution,
independent code review, security and performance assessments, docs, release readiness. Do not deploy anything.
```

## 3. What happens (and what you do)
| Step | Orchestrator action | You |
| :- | :- | :- |
| Discovery | `scripts/sdlc init`, `project-discovery`, records build/test commands | confirm profile |
| Requirements | `business-analyst` → `docs/requirements/*`, open questions | **answer clarifying questions**; Gate G1 |
| Architecture | `solution-architect`, then `database-architect` ∥ `api-architect`; independent design review | **approve design**; Gate G2 |
| Plan + build | task graph in `.sdlc/tasks/`; `software-developer` per module on a feature branch | approve any `REQUIRES_APPROVAL` change |
| Test | `testing-agent` runs real `mvn` commands; evidence in `.sdlc/evidence/` | — (Gate G4 needs real results) |
| Review | `code-review-agent` ∥ `security-engineer` ∥ `performance-engineer` | decide on HIGH findings (fix or `gate waive`) |
| Remediate | `software-developer` fixes approved findings; re-test, re-review | — |
| Docs + release | `documentation-agent`, `devops-engineer`, `qa-agent`; final report | **approve release**: `python3 scripts/sdlc gate approve --by <you>` |

## 4. Inspect
```bash
python3 scripts/sdlc task list
python3 scripts/sdlc gate status -v
python3 scripts/sdlc report --out docs/reports/execution-report.md
```

## 5. Smaller entry points
`/design-software …` (design only) · `/implement-feature …` · `/review-code` · `/security-audit` · `/fix-defects F-003` ·
`/run-tests` · `/prepare-release 1.0.0` · `/project-health`.

If Maven/Docker are missing the framework reports **NOT EXECUTED** for those steps and the corresponding gates stay failed: it never substitutes assumptions for results.
