# Security and governance guide

## Controls (defence in depth)
| # | Control | Mechanism | Tested by |
| :- | :- | :- | :- |
| 1 | Least-privilege permissions | `permissions` allow/ask/deny in `settings.json`; default mode `default` | `test_settings.py` |
| 2 | Command safety | `pretool_bash_guard.py` + `config/security/command-policy.json` (deny / ask) | `test_bash_guard.py` |
| 3 | Destructive operations need approval | deny: rm -rf /, force push, reset --hard, DROP/TRUNCATE, destroy…; ask: push, deploy, apply, publish, DB clients | `test_bash_guard.py` |
| 4 | Protected branches | pushes to `main/master/develop/release/*/production` denied (configurable) | `test_bash_guard.py` |
| 5 | Sensitive-file protection | `Read/Edit/Write` deny rules + `pretool_file_guard.py` (`protected-paths.json`) | `test_file_guard.py` |
| 6 | Secret exposure | prompt scan, write-content scan, post-write scan, command scan, `sdlc secrets-scan`, redaction in logs | `test_security_config.py`, hooks tests |
| 7 | Per-agent write scopes | `pretool_path_scope.py` in agent frontmatter | `test_file_guard.py::PathScopeTests`, `test_agents.py` |
| 8 | Human approval gates | G7 only via `sdlc gate approve` (permission system asks); waivers human-only with rationale | `test_quality_gates.py` |
| 9 | Quality gates | evidence-based, exit codes verified, thresholds configurable | `test_quality_gates.py` |
| 10 | Audit log | redacted JSON lines in `.sdlc/audit/` (git-ignored) | hooks tests |
| 11 | MCP least privilege | optional, read-only DB, env-var credentials | `test_mcp.py` |
| 12 | Untrusted content | stated in `CLAUDE.md`, rules, every agent and skill | `test_agents.py`, `test_skills.py` |

## Governance rules
No automatic production deploy, no automatic deletion of databases/repositories/user data, no automatic merge or push to protected
branches. Agents prepare releases; humans approve and execute. Material changes to approved requirements/architecture require an ADR and human approval.

## Threat model (framework itself)
| Threat | Mitigation | Residual risk |
| :- | :- | :- |
| Prompt injection via repo files / web / MCP | untrusted-data rules, no auto-execution, deny/ask policy independent of model | model may still be misled into *proposing* harmful but non-blocked actions; human review needed |
| Agent runs destructive command | permission deny rules + hook policy | regex policy can be evaded by obfuscation (e.g. `bash -c "$(echo cm0g…|base64 -d)"`); use OS sandbox/containers for untrusted repos |
| Agent leaks secrets | deny reads, secret scans, redacted logs | novel secret formats not in patterns; secrets in binary files |
| Agent tampers with its own guardrails | file guard asks for `.claude/**`, `config/security/**`; permissions ask rules | a human can approve a malicious edit; protect with CODEOWNERS/branch protection |
| Fabricated quality evidence | `command` evidence requires a recorded `exit_code: 0` produced by `sdlc evidence record`; QA re-runs | evidence JSON can be hand-written by someone with file access; reviewers should spot-check |
| Planted test command executed by Stop hook | runner allow-list + command policy | allow-listed runners still execute project code (`npm test` runs scripts): enable only for trusted repos |
| Hook bugs causing outage | fail-to-ask, timeouts, dry-run, tests | — |

## Data protection
Audit log stores tool names, paths, rule ids and redacted/truncated commands — not prompts, summaries or file contents. It is git-ignored by default. Do not ship it to external systems without review.

## Secure environment configuration
Use `.env.example` templates; real values from the shell or a secret manager. See `config/environments/`.

## Independent review of the controls
A separate reviewer agent attacked the hooks and CLI (14 findings: bypass variants of `rm`/`git push`/pipe-to-shell/secret reads,
forgeable gate evidence and ledger state, path traversal in evidence/deliverables, secret-pattern gaps, same-state transitions).
Fixed with regression tests: evidence confinement and allow-list binding, `.sdlc` state protection, broader command policy with
git global-option normalisation, value-scoped placeholder detection and extra secret patterns, id/path validation and locked ledger updates.
Accepted/documented residue: regex policy cannot be complete; Bash-capable agents are not path-scoped; evidence is not criterion-bound.
