# Architecture overview

## Principles
Native Claude Code features only · two-level hierarchy (no nested agents) · evidence over assertion · least privilege ·
deterministic enforcement in hooks (never an LLM prompt standing in for a security control) · everything optional is separate from the core.

## Components
```mermaid
flowchart LR
    subgraph Claude Code
      O[Orchestrator main thread] -->|Agent tool| SPEC[12 specialist subagents]
      SK[Skills / slash commands] --> O
      SK --> SPEC
      RU[Rules: CLAUDE.md + .claude/rules] --> O & SPEC
      HK[Hooks] -. intercept .-> O & SPEC
      ST[settings.json permissions] -. enforce .-> O & SPEC
    end
    O --> CLI[scripts/sdlc]
    HK --> CLI
    CLI --> STATE[(.sdlc: tasks, gates, evidence, audit)]
    O -. optional .-> MCP[MCP servers]
```

| Layer | Mechanism | Why |
| :- | :- | :- |
| Coordination | orchestrator runs as the **main thread** (`claude --agent …` or the `agent` setting) | only the main thread (or a nested subagent) can use the `Agent` tool; specialists are subagents without it |
| Specialists | `.claude/agents/*.md` | own context window, restricted tools, scoped write paths |
| Procedures | `.claude/skills/*/SKILL.md` | loaded on demand; also the slash commands |
| Standards | `CLAUDE.md` + `.claude/rules/` | `paths:` frontmatter limits stack-specific rules to matching files |
| Enforcement | hooks + permission rules | deterministic, testable, auditable |
| State | `.sdlc/` JSON files via `scripts/sdlc` | task ledger, gates, evidence, audit; human-readable and diffable |

## Delegation and communication
The orchestrator writes a **task brief** (task ID, project ID, description, objective, input context, expected deliverables,
dependencies, constraints, acceptance criteria, required tools, status), passes only file paths, and receives a reply ending in a
parsable contract block (`TASK_ID`, `STATUS`, `DELIVERABLES`, `EVIDENCE`, `OPEN_ISSUES`). The `SubagentStop` hook sends a
specialist back once if the block is missing. `scripts/sdlc task update … --status COMPLETED` refuses if deliverables are absent.
Statuses: NOT_STARTED, IN_PROGRESS, BLOCKED, COMPLETED, FAILED, REQUIRES_APPROVAL.

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant L as scripts/sdlc ledger
    participant A as Specialist
    participant H as Hooks
    O->>L: task create (deps, deliverables, acceptance)
    O->>L: task update IN_PROGRESS (refused if deps not COMPLETED)
    O->>A: Agent(brief)
    H-->>A: SubagentStart context (protocol reminder)
    A->>A: work inside write scope (PreToolUse path-scope hook)
    A-->>O: reply + contract block
    H-->>A: SubagentStop checks contract block
    O->>O: verify deliverables and evidence independently
    O->>L: task update COMPLETED (deliverables must exist)
    O->>L: gate record (evidence must exist / exit_code 0)
```

## Parallelism and isolation
Independent tasks with **disjoint write sets** run in parallel (e.g. database ∥ API architects; review ∥ security ∥ performance).
Parallel code changes use `isolation: worktree` on the Agent call or are serialised. Subagents are the default; agent teams are
an opt-in experimental alternative ([agent-teams.md](agent-teams.md)).

## Quality gates
G1 Requirements · G2 Architecture · G3 Implementation · G4 Testing · G5 Security · G6 Code review · G7 Release.
Defined in `config/quality-gates/default.json`, evaluated by `scripts/sdlc gate …`. A `pass` needs existing evidence; `command`
criteria need a real recorded `exit_code: 0`; coverage criteria compare a measured value with a configurable threshold; G7 needs a
human (`gate approve`, which the permission system always asks about). The `Stop` hook blocks "production ready" claims while a
mandatory gate fails.

## Security architecture
See [security guide](../security/security-and-governance.md). Layers: permission rules → PreToolUse policy hooks → per-agent path
scopes → secret scanning → audit log. Repository text, tool output and MCP responses are untrusted data.

## Observability
`.sdlc/audit/audit.jsonl` (redacted JSON lines: session, agent, task, status, policy decisions) → `scripts/sdlc report` renders
tasks, agent executions, gates, governance events and evidence. Format is plain JSON lines so any external system can ingest it.

## Decisions
- ADR-001 Orchestrator as main thread, specialists without `Agent` tool (two levels, no nesting).
- ADR-002 Skills instead of legacy `.claude/commands` for slash commands.
- ADR-003 Python-stdlib hooks (portable, testable) instead of shell+jq.
- ADR-004 JSON for runtime-read config; YAML only for human/Claude-read registries and profiles.
- ADR-005 MCP optional; no custom MCP server shipped (no requirement justifies one).
