# Known limitations

1. **Not exercised in a live Claude Code conversation.** The sandbox used to build this has no model access: Claude Code 2.1.353 parsed `settings.json` (it reported all 34 allow rules) but no agent/skill conversation was run. Agent and skill *behaviour* (quality of delegation, adherence to instructions) is untested.
2. **Hooks are tested with simulated payloads** built from the documented input schema, not with payloads captured from a live session. Field names were checked against the 2026-12-21 documentation; Claude Code may evolve them.
3. **Regex policy is a best-effort filter.** Obfuscated commands (encoding, indirection, interpreters) can evade `command-policy.json`. Combine with OS sandboxing, containers and review for untrusted repositories. The `if`/matcher behaviour for compound commands follows the documented rules but was not tested live.
4. **Per-agent write scopes use agent-frontmatter hooks.** Their enforcement inside subagents depends on Claude Code applying frontmatter hooks (documented, `hooks` field); not verified live. The global file guard and permissions still apply regardless.
5. **Evidence is trust-but-verify.** Gate evidence must be an existing file inside the project; `command` evidence must be a `.sdlc/evidence/` record from an allow-listed runner with `exit_code: 0`, and `.sdlc/{gates,evidence,tasks,state}` are write-protected from agent tools and shell redirects. A person (or a determined agent with an unguarded path) can still forge files, and evidence is not bound to a specific criterion. The QA agent re-runs checks; humans should spot-check.
5b. **Agents with `Bash` can write anywhere Bash can** (e.g. `python3 -c`, redirects not matching policy): the per-agent write scope covers the Write/Edit tools only. Reviewer/QA agents keep `Bash` to run tests and `git diff`; remove it from their `tools` for stricter isolation, or run untrusted work in a sandbox.
5c. **Shell policy false positives:** any command that mentions `.env`, `secrets/`, `*.pem`, `~/.ssh` etc. is denied (even `echo .env >> .gitignore`); use the Edit tool for such files.
6. **Stop-hook claim detection is heuristic** (phrases like "production ready"). It prevents accidental overstatement, not determined evasion.
7. **Test-on-stop executes project code** (`mvn test`, `npm test` run arbitrary scripts). Off by default; enable only for trusted repositories.
8. **Only the Java Enterprise profile is complete**; no sample Java application was built or compiled here, so Maven/Spring/Testcontainers instructions and CI examples are unexecuted templates (YAML parses; commands not run).
9. **MCP integrations are untested** (no credentials/network). Registry entries marked `unverified` need confirmation. No custom MCP server exists.
10. **Agent teams** (experimental) are documented but not configured or tested.
11. **Managed (enterprise) settings** are guidance only.
12. **Windows is not tested natively.** The code avoids POSIX-only APIs (no `/dev/null`; `fcntl` on POSIX and `msvcrt` on Windows; explicit UTF-8 I/O), but the suite was only run on Linux (including a forced non-UTF-8 locale). Hooks assume `python3` on PATH; on Windows run scripts as `python scripts/<name>` or `py -3 scripts/<name>`.
13. **Parallel worktree isolation** relies on Claude Code's `isolation: worktree`; merge of parallel results is a human/orchestrator task.
14. **Audit log is local**; no external monitoring connector is shipped (the format is ready for one).
15. **No automated OpenAPI semantic validation** beyond the bundled structural validator; use Spectral/Redocly where available.
