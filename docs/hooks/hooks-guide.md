# Hooks guide

Configured in `.claude/settings.json` (exec form: `command: python3`, `args: [script]`, with `${CLAUDE_PROJECT_DIR}`),
implemented in `.claude/hooks/scripts/` (Python standard library, no network, never call `claude`), tested in `tests/hooks/`.
Events and JSON fields were verified against the hooks reference for Claude Code 2.1.x.

## Inventory
| Script | Event (matcher) | Responsibility | Can block? | Timeout |
| :- | :- | :- | :- | :- |
| `session_start.py` | SessionStart (`startup\|resume\|clear\|compact`) | audit; restore project, task ledger and gate status as context | no | 15 s |
| `user_prompt_submit.py` | UserPromptSubmit | block prompts containing credentials; audit (length only) | yes | 10 s |
| `pretool_bash_guard.py` | PreToolUse (`Bash`) | deny/ask by `config/security/command-policy.json`; protected-branch pushes | deny / ask | 10 s |
| `pretool_file_guard.py` | PreToolUse (`Read\|Write\|Edit\|MultiEdit\|NotebookEdit`) | protected files (`protected-paths.json`), secret content in writes, framework-config edits ask | deny / ask | 10 s |
| `pretool_path_scope.py` | PreToolUse in **agent frontmatter** | per-agent write scope (args = allowed prefixes) | deny | 10 s |
| `posttool_secret_scan.py` | PostToolUse (`Write\|Edit\|MultiEdit`) | scan written file for secrets, warn Claude; record changed files | no (context) | 10 s |
| `posttool_format.py` | PostToolUse (`Write\|Edit\|MultiEdit`) | auto-format with an **already installed** formatter; optional lint | no | 60 s |
| `permission_request.py` | PermissionRequest | defence in depth: deny policy violations; never auto-allow | deny | 10 s |
| `subagent_start.py` | SubagentStart | log start; inject protocol reminder | no | 10 s |
| `subagent_stop.py` | SubagentStop | log result/status; require the contract block once | once | 10 s |
| `stop_gate.py` | Stop | block unsupported "production ready" claims, flag IN_PROGRESS tasks, optionally run real tests | yes (loop-safe) | 600 s |
| `pre_compact.py` | PreCompact | stdout = what the summary must preserve (tasks, gates, ADRs) | no | 10 s |
| `post_compact.py` | PostCompact | audit only (summary text never stored) | no | 10 s |
| `session_end.py` | SessionEnd | audit; last-session marker | no | 10 s |
| `_lib.py`, `_policy.py`, `_gates.py` | — | shared helpers: audit/redaction, policy evaluation, gate evaluation | — | — |

## Safety properties
- **Fail-safe:** malformed input → non-blocking error (exit 1, logged, no traceback); internal policy error or missing policy file → `ask` (human decides), never silent allow; audit-write failures never break a hook.
- **Loop safety:** `Stop`/`SubagentStop` do nothing when `stop_hook_active` is true (Claude Code also caps consecutive continuations at 8). Blocks happen at most once per cause.
- **No recursion:** hooks never launch Claude; subprocess-spawning hooks honour `SDLC_HOOK_ACTIVE`; security guards deliberately ignore it so it cannot be used as a bypass.
- **No secrets in logs:** everything passes `redact()` (patterns in `config/security/secret-patterns.json`); values are truncated at 500 characters.
- **Deterministic:** every security control is a command hook with regexes/globs — no LLM prompt is used as a substitute.
- **Dry run:** `SDLC_HOOKS_DRY_RUN=1` (set in `.claude/settings.local.json` or the shell) logs `dry_run_would_deny|ask|block|format|run_tests` to the audit log and changes nothing.

## Toggles (settings `env` or environment)
`SDLC_HOOKS_DRY_RUN` · `SDLC_HOOK_FORMAT` (default 1) · `SDLC_HOOK_LINT` (0) · `SDLC_HOOK_TEST_ON_STOP` (0) · `SDLC_TEST_TIMEOUT` (300 s) · `SDLC_PROTECTED_BRANCHES`.
Test-on-stop runs `commands.test` from `.sdlc/state/project.json` **only** if it starts with an allow-listed runner (mvn, gradle, npm, pytest, go, …) and passes the command policy; the result is stored as evidence.

## Testing a hook by hand
```bash
echo '{"tool_name":"Bash","tool_input":{"command":"git push --force"}}' | CLAUDE_PROJECT_DIR=$PWD python3 .claude/hooks/scripts/pretool_bash_guard.py
```
Output: JSON with `permissionDecision: "deny"`. Run `python3 scripts/validate-framework --only hooks -v` for the suite.

## Important Claude Code behaviours
- Project hooks and permissions apply only in a **trusted** workspace (untrusted folders ignore them).
- PreToolUse hooks do not bypass permission rules: deny/ask rules in `settings.json` still win.
- PreToolUse does not fire for `@file` mentions: `Read(...)` deny rules in settings cover that path.
- The hook regex policy is best-effort: obfuscated commands can evade it. Treat it as one layer next to permissions, review and sandboxing (see known limitations).
