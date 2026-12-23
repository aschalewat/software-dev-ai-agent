# Skills and commands guide

In current Claude Code a skill directory `.claude/skills/<name>/SKILL.md` **is** a slash command `/<name>`; the legacy
`.claude/commands/` files are not used (fewer features). Frontmatter fields used: `name`, `description`, `argument-hint`,
`disable-model-invocation`, `allowed-tools` (read-only skills only). Every skill has the sections Invocation, Inputs,
Preconditions, Workflow, Expected outputs, Validation criteria, Error handling. Skills do not repeat `CLAUDE.md`; shared
rules live in `.claude/rules/`. Skills marked **user-only** use `disable-model-invocation: true` (they change files or give a
go/no-go verdict) and therefore cannot be preloaded into subagents.

## Core skills (26)
| Skill | Mode | Description |
| :- | :- | :- |
| `api-design` | auto + user | Design a REST API: resource model, operations, status codes, schemas, error model, auth, versioning, pagination, idempotency and rate limits, producing an API design document. |
| `api-testing` | auto + user | Test REST APIs against the OpenAPI contract: positive, negative, boundary, authN/authZ and contract-conformance tests using the profile's tools (REST-assured, MockMvc, Postman/Newman, schemathesis). |
| `architecture-design` | auto + user | Produce the solution architecture: context/container/component/deployment diagrams, quality-attribute design, security and resilience design, technology selection and ADRs. |
| `bug-investigation` | auto + user | Investigate a defect systematically: reproduce, isolate, find root cause with evidence, assess impact and propose a fix and regression test, without changing production code. |
| `bug-remediation` | user-only | Fix approved defects or review findings: failing regression test first, minimal change, full relevant test run, evidence, and a traceable commit. Only on explicit delegation. |
| `cicd-generation` | user-only | Generate CI/CD pipelines for GitHub Actions or GitLab CI with build, test, analysis, dependency and secret scans, packaging, non-prod deploy and manual production approval. |
| `code-review` | auto + user | Independent, evidence-based review of changed code producing severity-classified findings (CRITICAL..INFORMATIONAL) with location, impact, evidence and remediation. Never edits code. |
| `create-user-stories` | auto + user | Turn approved requirements into INVEST user stories with Given/When/Then acceptance criteria, priorities and estimates, linked to requirement IDs. |
| `database-design` | auto + user | Design the database end to end: data requirements, conceptual ERD, normalised logical model, physical model, constraints, indexes, DDL, migrations and data dictionary. |
| `dependency-audit` | auto + user | Inventory and audit third-party dependencies for known vulnerabilities, outdated versions, licence risk and unnecessary packages using the ecosystem's installed tools. |
| `docker-build` | user-only | Create and validate a production-grade Dockerfile and .dockerignore (multi-stage, non-root, healthcheck) and build the image locally; never pushes images. |
| `documentation-generation` | auto + user | Generate or update technical documentation (README, architecture, onboarding, API, database, install, configuration, troubleshooting, runbooks, release notes) verified against the code. |
| `generate-erd` | auto + user | Generate an entity-relationship diagram in Mermaid (erDiagram) from requirements, a schema or DDL, with keys, cardinality and notes. |
| `generate-openapi` | auto + user | Write and validate an OpenAPI 3.1 contract from the API design, with schemas, examples, security and error responses; run the bundled structural validator. |
| `implementation-planning` | auto + user | Break approved design into an ordered, dependency-aware implementation plan of small tasks with expected files, acceptance criteria and parallelisation guidance. |
| `integration-test-generation` | auto + user | Create integration tests against real dependencies (Testcontainers PostgreSQL, embedded brokers, MockMvc/WebTestClient) covering persistence, transactions and component wiring, then run them. |
| `performance-review` | auto + user | Assess performance and scalability: queries and indexes, N+1, caching, concurrency, memory, API latency, with measurements where possible and a load/stress test plan. |
| `production-readiness` | user-only | Final production-readiness verdict: operability (monitoring, alerting, runbooks, capacity), resilience, security posture, data protection, rollback and maturity level per area. Never deploys. |
| `project-discovery` | auto + user | Inspect an existing or empty repository and report its technologies, structure, build system, dependencies, tests, docs, configuration and architecture. Use at the start of any engagement. |
| `project-health-check` | auto + user | Check the health of the project and the framework: structure, configuration validity, tests, hooks, gates, stale tasks, dependency and secret posture; report real results only. |
| `refactoring` | user-only | Behaviour-preserving refactoring in small verified steps, protected by tests, with clear scope and a before/after summary. |
| `release-readiness` | user-only | Assess release readiness against Gates G1–G7 using real evidence: requirements, tests, reviews, security, documentation, deployment config and rollback; produce a go/no-go recommendation for the human. |
| `requirements-analysis` | auto + user | Analyse a business need and produce structured business, functional and non-functional requirements with open questions, assumptions and a traceability matrix. |
| `security-audit` | auto + user | Run a security assessment: STRIDE threat model, OWASP Top 10 review, authN/authZ, injection/XSS/CSRF, secrets scan, dependency vulnerabilities, secure configuration and container security. |
| `software-development` | auto + user | Implement approved design in production-quality code following the active profile and rules, with unit tests, logging, error handling and security controls; run the real build and tests. |
| `unit-test-generation` | auto + user | Generate deterministic unit tests (JUnit 5 + Mockito for Java; pytest/Jest per profile) covering happy, negative and boundary paths for given classes or modules, then run them. |

## Command entry points (13 more; `/security-audit` and `/production-readiness` are the core skills above)
| Command | Mode | Description |
| :- | :- | :- |
| `analyse-requirements` | user-only | Entry point: analyse requirements with the Business Analyst agent: requirements, user stories, acceptance criteria, open questions and traceability matrix. |
| `build-software` | user-only | Entry point: build a software application through the full SDLC (requirements, architecture, database, API, implementation, tests, independent review, security, docs, release readiness). |
| `design-api` | user-only | Entry point: design the REST API with the API Architect: resource model, OpenAPI 3.1 contract, error model, auth, versioning and validated examples. |
| `design-database` | user-only | Entry point: design the database with the Database Architect: ERD, schema, DDL, migrations, data dictionary and database design document. |
| `design-software` | user-only | Entry point: design only. Produce requirements, architecture, database design, API contract, independent design review and an implementation plan, without writing application code. |
| `fix-defects` | user-only | Entry point: remediate approved defects or review findings through the bug-fixing workflow, with regression tests, re-test and re-review. |
| `generate-documentation` | user-only | Entry point: generate or update technical documentation verified against the code via the Documentation agent. |
| `implement-feature` | user-only | Entry point: implement a feature end to end: plan, develop on a feature branch, unit/integration tests, independent review and security/performance checks. |
| `prepare-release` | user-only | Entry point: prepare a release: release-readiness assessment, QA verification, deployment config, rollback plan, release notes and a go/no-go package for human approval. Never deploys. |
| `project-health` | user-only | Entry point: project and framework health check with real command results (config validity, hooks, tests, gates, stale tasks, secrets). |
| `refactor` | user-only | Entry point: behaviour-preserving refactoring with test protection and independent review. |
| `review-code` | user-only | Entry point: independent code review of current changes with severity-classified findings; optionally adds security and performance reviews. Does not modify code. |
| `run-tests` | user-only | Entry point: run the project's real test suites and report actual results, coverage and failures with evidence; never claims a pass that was not executed. |

## Supporting files
`project-discovery/scripts/discover.py` (repository inventory) · `generate-openapi/scripts/validate_openapi.py` (structural OpenAPI validator) ·
reference checklists/templates under each skill's `references/` (code review findings and severity, OWASP checklist, REST/schema
checklists, RCA template, release checklist, Dockerfile and CI examples).

## Writing a new skill
Copy an existing `SKILL.md`, keep the seven sections, make the description start with the key use case (≤ 1,000 characters),
add `disable-model-invocation: true` if it can change state, run `python3 scripts/validate-framework`.
