# Installation

## Prerequisites
| Tool | Required | Notes |
| :- | :- | :- |
| Claude Code (recent 2.1.x) | yes | tested with 2.1.353; `claude --version` |
| Python 3.9+ | yes | hooks and scripts (stdlib only). PyYAML optional (YAML validations report NOT EXECUTED without it) |
| git | yes | |
| jq, Docker, JDK 17+/Maven, Node | per profile | only for the stack you build |

## Use this repository directly
```bash
git clone <repo-url> && cd software-dev-ai-agent
python3 scripts/setup                 # creates .claude/settings.local.json and .env from templates (never overwrites)
python -m pip install -r requirements-dev.txt   # PyYAML (required by validate-framework)
python3 scripts/validate-framework    # expect: PASS
python3 scripts/health-check
claude                                # trust the folder when asked: project hooks/permissions apply only to trusted folders
```

## Add the framework to an existing project
```bash
python3 scripts/setup --install-into /path/to/project --dry-run   # preview
python3 scripts/setup --install-into /path/to/project             # copies .claude, config, mcp, scripts, templates, workflows, CLAUDE.md, .env.example; skips existing files
cd /path/to/project
git diff --stat                                                    # review what was added; merge CLAUDE.md/settings by hand if you had your own
python3 scripts/sdlc init --project my-app --profile java-enterprise
```
Add the lines from this repository's `.gitignore` (local settings, `.env`, `.sdlc/audit/`, `.sdlc/evidence/`).

## Optional
User-level install: copy agents/skills to `~/.claude/agents` and `~/.claude/skills` to use them everywhere (project files take priority per Claude Code's precedence rules). MCP: see the [MCP guide](../mcp/mcp-guide.md).
