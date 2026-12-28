# Accelerator

Turn this framework into a starting point for the next engagement. One config file in, one ready project out.

```bash
python3 scripts/accelerator params                              # every parameter, type and whether it is required
cp accelerator/engagement.example.json my-engagement.json      # edit
python3 scripts/accelerator validate my-engagement.json
python3 scripts/accelerator init my-engagement.json --target ../my-project --dry-run
python3 scripts/accelerator init my-engagement.json --target ../my-project
cd ../my-project && python3 scripts/validate-framework && claude --agent software-engineering-orchestrator
```

What `init` does: copies the framework payload listed in `manifest.json` (never overwriting existing files, so re-running is
safe and an existing project can be topped up), applies the parameters, generates `.claude/rules/engagement.md`, an eval case,
an example request, `.mcp.json` (only for the servers you enable) and `engagement.json`, then runs `sdlc init` and sets the
stack commands. It writes nothing outside `--target`, and refuses a target inside this repository.

Files:

| File | Purpose |
| :- | :- |
| `schema/engagement.schema.json` | the parameter schema (JSON Schema subset, validated by the bootstrap itself) |
| `engagement.example.json` | a complete example (Python/FastAPI) |
| `manifest.json` | payload, exclusions and which paths each asset owns |
| `../scripts/accelerator` | the bootstrap command (standard library only) |
| `../mcp/servers/sdlc-ledger/` | read-only MCP server for the task ledger and gates |
| `../docs/accelerator/insights.md` | what is reusable, what is not, what can be parametrized |

Safety properties: parameters can tighten but not weaken the safety model. `max_open_critical` is fixed at 0, human release
approval (G7) cannot be removed, broad permission allow rules are rejected, and protected branches must include the default branch.
Secrets never go into the config: MCP credentials stay `${ENV_VAR}` references and `.env` is not rendered.
