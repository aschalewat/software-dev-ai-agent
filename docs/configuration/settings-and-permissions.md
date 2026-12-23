# Settings and permissions guide

## Files and precedence
| Scope | File | Shared | Notes |
| :- | :- | :- | :- |
| Managed (enterprise) | system managed-settings location / MDM / server-managed | all users, cannot be overridden | highest precedence |
| CLI | `--settings`, flags | session | below managed |
| Local project | `.claude/settings.local.json` | **no** (git-ignored) | personal overrides; template: `.claude/settings.local.json.example` |
| Project | `.claude/settings.json` | yes (committed) | this framework's defaults |
| User | `~/.claude/settings.json` | no | personal defaults across projects |

Precedence (high → low): managed → command line → local project → project → user. Permission rules evaluate **deny → ask → allow**
and the first match wins; an allow rule can never carve an exception out of a deny rule. Hook decisions never override permission rules.
Settings files are strict JSON (no comments, no trailing commas). Project settings and hooks only apply in a trusted workspace.

## What `.claude/settings.json` sets
- `env`: framework toggles only (no secrets).
- `permissions.defaultMode: "default"` (prompts); `bypassPermissions`/`dontAsk` are intentionally not used.
- **allow** (34 rules): read-only git, framework scripts, build/test commands (mvn/npm/pytest), `git add/commit`, new-branch creation, `docker build`.
- **ask** (human decides): `git push/merge/rebase/reset/checkout/stash/tag`, `gate approve`, `docker push/run/compose up`, `mvn deploy`, `npm publish/install`, `pip install`, `gh pr merge`, `psql`, `kubectl`, `terraform apply`, edits to settings/hooks, `WebFetch`.
- **deny**: reads/edits of `.env*`, keys/certs, `~/.ssh`, `~/.aws`, `~/.kube`, `.git/**`; force-push, `git clean`, `reset --hard`, `rm -rf /` variants, `sudo`, pipe-to-shell, `chmod 777`, `dd`, `mkfs`, `terraform destroy`, `kubectl delete`, `docker system prune`, `dropdb`.
- `hooks`: see the [hooks guide](../hooks/hooks-guide.md).

## Customising
| Need | Do |
| :- | :- |
| Personal tweaks | copy the example to `.claude/settings.local.json` |
| Run sessions as the orchestrator | `"agent": "software-engineering-orchestrator"` in the local file |
| Change models | agent frontmatter `model:` or env `CLAUDE_CODE_SUBAGENT_MODEL` / `ANTHROPIC_MODEL` |
| Allow another build tool | add `Bash(<tool> <subcommand> *)` (put `*` after the subcommand) |
| Enable agent teams | `"env": {"CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS": "1"}` (experimental) |
| Rehearse hooks | `SDLC_HOOKS_DRY_RUN=1` |

## User-level guidance
Keep personal credentials and global preferences in `~/.claude/settings.json` and shell environment; never add secrets to project files.
Keep project allow rules narrow; prefer asking over allowing for anything that publishes, deploys or deletes.

## Enterprise managed settings (guidance, not shipped)
Organisations can enforce policy that users cannot override. Keys documented in the settings reference include
`permissions.disableBypassPermissionsMode`, `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`, `allowManagedMcpServersOnly`
and managed `.claude/agents` definitions. Recommended baseline: disable bypass mode, deploy the deny rules from this framework's
`settings.json` as managed rules, restrict MCP servers to an allow-list, and distribute the hook scripts at a managed path.
Delivery mechanisms and file locations differ per OS and MDM: follow https://code.claude.com/docs/en/managed-settings. This repository does not ship a managed file because it would apply to every project on a machine; the framework has **not** been tested as managed policy.

## Security implications
Allow rules widen what runs without a prompt: review every addition. A committed `settings.json` is code that executes on contributors' machines (hooks): treat changes like code review items (the file guard asks before an agent edits it). Never commit `settings.local.json`.
