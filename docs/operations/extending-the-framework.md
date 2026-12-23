# Extending the framework

| Goal | Steps |
| :- | :- |
| New agent | create `.claude/agents/<name>.md` (quote `description`; list `tools` without `Agent`; add a `hooks` write scope unless it edits production code); add it to the orchestrator's `Agent(...)` list, `tests/agents/test_agents.py` lists, workflows and the agents guide |
| New skill / command | `.claude/skills/<name>/SKILL.md` with the seven sections; `disable-model-invocation: true` if it changes state; document in the skills guide |
| New rule | `.claude/rules/<name>.md`; add `paths:` for stack-specific content |
| New technology profile | copy `java-enterprise.yaml`; list real rule files; optionally add stack skills/references |
| New hook | script in `.claude/hooks/scripts/`, wiring in `settings.json` (exec form, timeout), tests in `tests/hooks`, docs row; use only documented events/fields; fail safe; log via `_lib.audit` |
| New gate/criterion | edit `config/quality-gates/default.json` (kind: file/command/value/human); the orchestrator and tests read it dynamically |
| New MCP server | registry entry (all fields), template with `${VAR}` credentials, security notes, health check; verify the vendor README; keep it optional |
| New policy rule | add to `config/security/command-policy.json` with `id`, `regex`, `reason` and a test case |
| Export to external monitoring | consume `.sdlc/audit/audit.jsonl` (stable JSON lines) or add an `http` hook that forwards a redacted subset |
| Custom output style | `.claude/output-styles/<name>.md` (example: `engineering-report`) |
