# Troubleshooting

| Symptom | Likely cause | Fix |
| :- | :- | :- |
| Hooks/permissions seem ignored; startup message "folder is not trusted" | project settings only apply to trusted workspaces | trust the folder (interactive) or put rules in user/managed settings |
| `/agents` or `--agent` does not show an agent | frontmatter YAML error (e.g. unquoted `:` in `description`) | run `python3 scripts/validate-framework --only agents`; quote descriptions |
| A skill does not appear | wrong directory/name, YAML error | skills live in `.claude/skills/<name>/SKILL.md`; run `--only skills` |
| Everything gets denied | policy too strict for a legit command | check `.sdlc/audit/audit.jsonl` for `rule=`; add a narrow allow rule or adjust `config/security/command-policy.json` (code-review it) |
| Unexpected prompts for a command | matched an `ask` rule | intended for push/deploy/DB; approve or restructure the command |
| Agent cannot write a file | per-agent write scope | report to orchestrator; if the scope is wrong edit the agent's hook args |
| `Stop` keeps blocking | IN_PROGRESS tasks or false "ready" claim | update the ledger (`task update`) or fix the wording; it blocks once per cause |
| Tests did not run on stop | `SDLC_HOOK_TEST_ON_STOP` not 1, no `commands.test`, runner not allow-listed, no changed files | see `docs/hooks/hooks-guide.md`; check audit events `test_on_stop_refused` |
| `sdlc: not initialised` | missing `.sdlc/` | `python3 scripts/sdlc init --project … --profile …` |
| `task update … COMPLETED` exit 4 | deliverables missing | create the files or correct the paths in the task |
| Gate stays FAIL | evidence missing/`exit_code != 0`/below threshold | `python3 scripts/sdlc gate status -v` lists the reason |
| YAML checks NOT EXECUTED | PyYAML missing | `pip install pyyaml` (optional) |
| Formatter not run | none installed | install ruff/prettier/google-java-format; hooks never install tools |
| `python3` not found / scripts do not run (Windows) | no `python3` alias, no shebang support | run `python scripts/validate-framework` or `py -3 scripts/validate-framework`; make `python3` resolvable on PATH for hooks |
| Hook crashes | script error | run it by hand with sample JSON (see hooks guide); audit log has `hook_error` |

Diagnostics: `python3 scripts/diagnostics` (no secrets printed). Rehearse safely: `SDLC_HOOKS_DRY_RUN=1`.
