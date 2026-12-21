# Release management workflow

Entry: `/prepare-release <version>`. The framework **prepares** releases; it never deploys to production or pushes tags.

1. `qa-agent`: verify acceptance criteria, traceability, evidence freshness (`production-readiness`, `release-readiness` references).
2. `devops-engineer`: validate pipeline, Docker image (`docker-build`), deployment configuration, monitoring, **rollback plan** (`docs/operations/rollback-plan.md`).
3. `documentation-agent`: release notes, CHANGELOG, runbooks.
4. `security-engineer`: final dependency and secrets scans (Gate G5 evidence).
5. Orchestrator: run `release-readiness`; present GO / NO-GO / GO WITH CONDITIONS with gate table.
6. Human: reviews, then records approval with `python3 scripts/sdlc gate approve --by <name>` (permission system asks). Tagging, pushing and deploying remain human actions.
