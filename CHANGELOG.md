# Changelog
All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and semantic versioning.

## [Unreleased]
### Added
- Accelerator: `accelerator/` (engagement parameter schema, example, manifest), `scripts/accelerator` (`params`, `validate`, `init`) and `docs/accelerator/insights.md`.
- `sdlc-ledger` MCP server (`mcp/servers/sdlc-ledger/`): read-only task, gate and config tools; registry entry and template; registry verification label `in-repo-tested`.

### Removed
- The ABS website (`site/`, `scripts/update-feeds.py`, `static.yml`, `update-feeds.yml`) moved with history to https://github.com/aschalewat/abs-website (new Pages URL: https://aschalewat.github.io/abs-website/).

### Fixed
- `test_complete_sdlc_covers_all_twelve_phases_and_all_agents` failed on the column-aligned phase table.
- Windows portability: removed `/dev/null` use (`validate-framework` failed with FileNotFoundError), explicit UTF-8 for file, subprocess and stdio I/O, cross-platform file locking, `.gitattributes` for LF endings. Windows not tested natively.
- Tests no longer use `git init -b` or `git branch --show-current` (older Git); evidence/test-on-stop runs map `python3` to `sys.executable` (Windows Store stub); `requirements-dev.txt` added; `validate-framework` now FAILs (with an install hint) when mandatory PyYAML is missing unless `--allow-missing-deps`.

### Added
- Offline eval layer (`evals/`): golden cases from `examples/requests/`, deterministic routing/ledger checks, task-brief and reply-contract graders, optional LLM-judge rubric; `.github/workflows/ci.yml` runs `validate-framework` and the evals.
- Orchestrator and 12 specialist subagents with least-privilege tools and per-agent write scopes.
- 26 skills and 13 slash-command skills; 18 modular rules (stack-specific ones path-scoped).
- Hooks for SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, PermissionRequest, SubagentStart/Stop, Stop, PreCompact, PostCompact, SessionEnd.
- `scripts/sdlc`: task ledger with dependencies, evidence recording, secrets scan, quality gates G1–G7, execution report.
- Technology profiles (Java Enterprise complete; JS/TS, Node, Python, React, Angular, microservices, event-driven, MuleSoft as extension points).
- MCP registry and templates (all optional, disabled by default).
- Framework test suite and `scripts/validate-framework`.
- Hardening after independent review (evidence confinement, state protection, broader command policy, secret patterns).
