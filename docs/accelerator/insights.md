# Insights: using the Software Development Agent as an accelerator

Short answer: yes. Most of the build is already reusable. What is missing is a single place that says
"these are the values that change per engagement" and a command that applies them. This change adds both
(`accelerator/`, `scripts/accelerator`) without altering any framework behaviour.

## 1. What is reusable as is

| Area | Where | Why it is engagement-neutral |
| :- | :- | :- |
| Orchestration model | `CLAUDE.md`, `.claude/agents/software-engineering-orchestrator.md`, `.claude/rules/agent-protocol.md` | Two-level hierarchy, task brief, reply contract and status model do not mention any product or stack. |
| Specialist role prompts | `.claude/agents/*.md` (12) | Role, procedure and operating rules are stack-neutral. Only `security-engineer` mentions Java tooling. |
| Skills and slash commands | `.claude/skills/` (26 skills, 13 entry points), `workflows/` | Procedures plus checklists; they read the active profile for commands. |
| Safety layer | `.claude/hooks/`, `config/security/*.json`, `.claude/settings.json` | Deterministic guards (bash policy, protected paths, secret scan, path scope, stop gate), covered by hook tests. |
| Ledger and gates engine | `scripts/sdlc`, `config/quality-gates/default.json` | File-based tasks, evidence and gates under `.sdlc/`, standard library only. |
| Deliverable templates | `templates/` | Requirements, ADR, threat model, runbook, rollback plan and so on. |
| Always-on rules | `.claude/rules/{security,logging,performance,code-review,architecture,exception-handling,coding-standards,git-conventions}.md` | Language-neutral. |
| Validation | `tests/`, `scripts/validate-framework`, `evals/` | 158 framework tests and 41 offline eval checks; no API key or network. |
| MCP registry | `mcp/registry.yaml`, `mcp/examples/` | Everything is off by default; templates use `${ENV}` for credentials. |

## 2. What is engagement-specific today

| Item | Where | Issue |
| :- | :- | :- |
| Default stack | `scripts/sdlc init --profile` default, `CLAUDE.md` line "default: java-enterprise" | Java is the only profile marked `complete`; the other eight (python, nodejs, react, angular, event-driven, microservices, mulesoft, javascript-typescript) are `extension-point` stubs with commands and a few rules. |
| Java-flavoured rules | `.claude/rules/{java,spring-boot,sql}.md`, `docker-build` and `cicd-generation` references | Correctly path-scoped, so they do not load for other stacks, but they are dead weight outside Java. |
| Java-shaped path scopes | `api-architect` (`src/main/resources/openapi/`), `database-architect` (`src/main/resources/db/`), `testing-agent` (`src/test/`) | Hard-coded in each agent's hook arguments. Other stacks mostly fall under the generic `api/`, `db/`, `tests/` entries. **Not parametrized yet** (see open questions). |
| Sample engagement | `examples/requests/library-loans-build-software.md`, `evals/cases/build-software.json`, `docs/getting-started/first-run.md` | Demo of the framework, not part of a new engagement. |
| Model choices | `model:` in each agent's frontmatter | Opus for architecture, database, security, review and QA; Sonnet for the rest; orchestrator inherits. A judgement call, so it should be a parameter. |
| Repository identity | `CHANGELOG.md`, `README.md`, CI workflow, branch names | Framework's own history and docs. |
| Maturity claims | `docs/operations/maturity-assessment.md` | True for this repo only; a rendered project should not inherit them. |

## 3. What can be parametrized

Implemented in this change (all in one `engagement.json`, schema in `accelerator/schema/engagement.schema.json`):

| Parameter | Effect when rendered | Guard rails |
| :- | :- | :- |
| `engagement.id/name/description` | `sdlc init --project`, README, engagement rule | slug pattern |
| `stack.profile` | profile used by `sdlc init`, eval case, example request | must exist in `config/technology-profiles/` |
| `stack.commands.*` | `sdlc config set commands.*` (build, test, lint, format, dependency_audit) | `sdlc`'s own command allow-list still applies |
| `models.default`, `models.agents.*` | rewrites `model:` in agent frontmatter; orchestrator stays `inherit` unless named | alias or `claude-*` id; agent must exist |
| `quality.coverage_line_pct`, `max_open_high_unaccepted` | gate thresholds in `config/quality-gates/default.json` | `max_open_critical` is fixed at 0; G7 human approval cannot be removed |
| `git.protected_branches`, `default_branch` | `SDLC_PROTECTED_BRANCHES` in `.claude/settings.json` | must include the default branch |
| `git.branch_prefixes`, `repositories`, `pull_request_notes` | generated `.claude/rules/engagement.md` (always-on, additive) | guidance only; never relaxes a base rule |
| `permissions.extra_allow/extra_deny` | appended to `.claude/settings.json` | bare tool names and wildcards rejected for allow |
| `hooks.format/lint/test_on_stop/dry_run` | `env` flags in `.claude/settings.json` | none, they are existing switches |
| `mcp.enable` | writes `.mcp.json` from registry templates | names must exist in `mcp/registry.yaml`; credentials stay `${ENV}` |
| `context.domain_notes`, `glossary` | engagement rule | length limits |
| `evals.request/entry_skill/expected_agents/plan/sample_file` | generates `evals/cases/<id>.json` and `examples/requests/<id>.md` | agents and skills must exist; plan dependencies must point backwards |

Candidates for a later iteration (deliberately not done, they change behaviour or need a decision):

- Per-agent write scopes (`pretool_path_scope.py` arguments) so non-Java stacks get `openapi/` and `migrations/` locations that match their layout.
- Optional gates (making G1 to G6 criteria non-mandatory). Today the schema cannot weaken a gate.
- Real profiles for python, nodejs and the others (rules, Dockerfile and CI references), promoting them from `extension-point`.
- Eval rubric weights (`evals/rubric.md`) per engagement, and live (model-run) evals; today evals are offline and say nothing about output quality.
- Agent role prompt overrides (for example an industry-specific business-analyst addendum). The engagement rule covers most of this without editing role files.

## 4. Proposed accelerator asset set

| Asset | Contents | Parameters | Location |
| :- | :- | :- | :- |
| Agent template | agents, skills, rules, hooks, settings, workflows, templates | models, permissions, hooks, branches, context | rendered from `.claude/`, `workflows/`, `templates/`, `CLAUDE.md` |
| Technology profiles | one YAML per stack with commands, rules and quality bar | `stack.profile`, `stack.commands.*` | `config/technology-profiles/` |
| Quality gates | G1 to G7 with thresholds | `quality.*` | `config/quality-gates/default.json` |
| MCP server | `sdlc-ledger`: read-only task, gate and config view over stdio (new); registry of third-party servers | `mcp.enable` | `mcp/servers/sdlc-ledger/`, `mcp/registry.yaml` |
| Eval suite | graders, golden samples, case runner and a generated per-engagement case | `evals.*` | `evals/`, generated `evals/cases/<id>.json` |
| Bootstrap | `scripts/accelerator` with `params`, `validate` and `init` | the config file | `scripts/accelerator`, `accelerator/` |
| Manifest | which paths belong to which asset and which parameters touch them | n/a | `accelerator/manifest.json` |

The MCP server is intentionally small and read-only. It lets another client (a dashboard, a chat assistant, another
agent) see progress without shell access, and it cannot approve gates. A write-capable or product-specific MCP server
(for example one wrapping the engagement's own API or data) is an engagement decision and is not included.

## 5. Verification and limits

- `python3 scripts/validate-framework` and `python3 evals/run_evals.py` pass on this branch, including 17 new tests for the validator, the renderer and the MCP server.
- A project rendered from `accelerator/engagement.example.json` was also run through its own `validate-framework` and `run_evals.py` (158 passed, 41/41 checks) and `sdlc init` was executed in it.
- Not tested: live Claude Code sessions, the MCP server against a real MCP client, and Windows paths.
- One pre-existing failure was fixed on the way: `test_complete_sdlc_covers_all_twelve_phases_and_all_agents` required unpadded table rows, but the workflow table is column-aligned.
