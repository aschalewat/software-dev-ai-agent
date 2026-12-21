# Changelog
All notable changes follow [Keep a Changelog](https://keepachangelog.com/) and semantic versioning.

## [Unreleased]
### Fixed
- Windows portability: removed `/dev/null` use (`validate-framework` failed with FileNotFoundError), explicit UTF-8 for file, subprocess and stdio I/O, cross-platform file locking, `.gitattributes` for LF endings. Windows not tested natively.

### Added
- Orchestrator and 12 specialist subagents with least-privilege tools and per-agent write scopes.
- 26 skills and 13 slash-command skills; 18 modular rules (stack-specific ones path-scoped).
- Hooks for SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, PermissionRequest, SubagentStart/Stop, Stop, PreCompact, PostCompact, SessionEnd.
- `scripts/sdlc`: task ledger with dependencies, evidence recording, secrets scan, quality gates G1–G7, execution report.
- Technology profiles (Java Enterprise complete; JS/TS, Node, Python, React, Angular, microservices, event-driven, MuleSoft as extension points).
- MCP registry and templates (all optional, disabled by default).
- Framework test suite and `scripts/validate-framework`.
- Hardening after independent review (evidence confinement, state protection, broader command policy, secret patterns).
