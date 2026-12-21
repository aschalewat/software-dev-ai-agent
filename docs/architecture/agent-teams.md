# Agent teams vs subagents

Verified against the Claude Code documentation (2026-12-21): **agent teams are experimental and disabled by default**
(`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). They differ from subagents in capabilities and limits:

| | Subagents (framework default) | Agent teams (opt-in) |
| :- | :- | :- |
| Stability | stable | experimental, known limitations |
| Communication | report back to the caller only | teammates can message each other |
| Nesting | orchestrator → specialist (specialists lack `Agent`) | one team per session; no nested teams; lead is fixed |
| Resume | supported | in-process teammates are not restored on resume |
| Cost | lower | higher (each teammate is a full session) |

**Recommendation:** use subagents for the SDLC pipeline (clear hand-offs, evidence-based verification). Consider a team only for
open-ended parallel investigation (e.g. competing hypotheses in `bug-investigation`) after enabling the variable in
`.claude/settings.local.json`. Team hooks (`TeammateIdle`, `TaskCompleted`) are available but not configured by this framework.
Neither mode changes the rules: all hooks, permissions and the ledger still apply. Agent teams were **not exercised** here.
