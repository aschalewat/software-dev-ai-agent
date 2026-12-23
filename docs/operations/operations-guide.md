# Production deployment and operations guide

"Production" here means two things.

## A. Operating the framework in a team
1. Pin a framework version (tag) and vendor it with `setup --install-into`; protect `.claude/**`, `config/**`, `scripts/**` with CODEOWNERS and required review.
2. Run `python3 scripts/validate-framework` in CI on the framework repo and `scripts/health-check` in each consuming project.
3. Decide policy per environment: developers use project settings; organisations deploy managed settings (see settings guide) with bypass mode disabled.
4. Ship audit data deliberately: `.sdlc/audit/` is local and git-ignored; forward `audit.jsonl` to your SIEM with your own agent if required (one JSON object per line: `ts`, `event`, `session_id`, `agent`, `rule`, …).
5. Upgrade routine: read the Claude Code release notes, re-verify frontmatter/hook fields against the docs, re-run the suite, update `CHANGELOG.md`.
6. Cost control: choose cheaper models for routine specialists via the `model:` field; limit `maxTurns`.

## B. Software built with the framework
The framework prepares but never performs production deployment.
- DevOps agent output: pipeline with manual production approval, Dockerfile, environment templates, runbook, **rollback plan** (G7).
- Release procedure (human): review `docs/reports/release-readiness-<v>.md` → `sdlc gate approve` → tag/merge/deploy through your normal controlled pipeline.
- Post-release: monitor health/alerts defined in the runbook; feed incidents into `/fix-defects`.

## Backup and recovery of framework state
`.sdlc/tasks/` and `.sdlc/gates/` are small JSON files: commit them if you want history (the generated `.sdlc/.gitignore` excludes audit/evidence). Evidence is reproducible by rerunning commands.
