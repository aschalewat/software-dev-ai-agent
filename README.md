# Multi-Agent Software Engineering Framework for Claude Code

A reusable, configurable AI engineering team built only from native Claude Code features — subagents, skills,
rules, hooks, settings and optional MCP servers. One **orchestrator** plans, delegates, verifies and enforces
quality gates across the whole SDLC; **12 specialists** do the work; deterministic **hooks** enforce safety.

```mermaid
flowchart TD
    H([Human]) --> O[software-engineering-orchestrator]
    O --> BA[business-analyst] & SA[solution-architect] & DB[database-architect] & API[api-architect]
    O --> DEV[software-developer] & T[testing-agent]
    O --> R[code-review-agent] & S[security-engineer] & P[performance-engineer]
    O --> OPS[devops-engineer] & D[documentation-agent] & Q[qa-agent]
    O --> G{{Quality gates G1–G7}}
    G --> A([Human release approval])
```

## Quick start
```bash
python3 scripts/setup                       # checks prerequisites, creates git-ignored local files
python3 scripts/validate-framework          # 143+ framework tests; non-zero exit on failure
claude --agent software-engineering-orchestrator
> /build-software A REST service for managing library loans with PostgreSQL ...
```
Use it in your own project: `python3 scripts/setup --install-into /path/to/project` (never overwrites), then
`python3 scripts/sdlc init --project my-app --profile java-enterprise`.

## What is inside
| Path | Purpose |
| :- | :- |
| `CLAUDE.md` | concise always-on guidance |
| `.claude/agents/` | orchestrator + 12 specialists ([guide](docs/agents/agents-guide.md)) |
| `.claude/skills/` | 26 skills + 13 slash-command entry points ([guide](docs/skills/skills-and-commands.md)) |
| `.claude/rules/` | modular, path-scoped standards ([guide](docs/configuration/rules-guide.md)) |
| `.claude/hooks/` | 14 deterministic hook scripts + tests ([guide](docs/hooks/hooks-guide.md)) |
| `.claude/settings.json` | permissions, env, hook wiring ([guide](docs/configuration/settings-and-permissions.md)) |
| `config/` | technology profiles, quality gates, security policies, environment templates |
| `mcp/` | optional MCP registry and templates ([guide](docs/mcp/mcp-guide.md)) |
| `workflows/` | complete SDLC, feature, bug-fix, review, release |
| `scripts/` | `sdlc` (tasks, gates, evidence, report), `validate-framework`, `setup`, `health-check`, `diagnostics` |
| `tests/` | independent framework tests |
| `accelerator/` | reuse the framework for a new engagement: parameter schema, bootstrap, read-only MCP server ([guide](accelerator/README.md), [insights](docs/accelerator/insights.md)) |

## Honest status
See [maturity assessment](docs/operations/maturity-assessment.md) and [known limitations](docs/operations/known-limitations.md).
Files being present is **not** production readiness: hooks and scripts are locally tested with simulated Claude Code
payloads; agent/skill behaviour in live sessions and MCP integrations are **not tested** in this repository's CI.

## Documentation
[Architecture](docs/architecture/overview.md) · [Install](docs/getting-started/installation.md) · [First run](docs/getting-started/first-run.md) ·
[Settings](docs/configuration/settings-and-permissions.md) · [Profiles](docs/configuration/technology-profiles.md) ·
[Security](docs/security/security-and-governance.md) · [Testing](docs/operations/testing-and-validation.md) ·
[Troubleshooting](docs/troubleshooting/troubleshooting.md) · [Extending](docs/operations/extending-the-framework.md) ·
[Operations](docs/operations/operations-guide.md)

License: MIT.
