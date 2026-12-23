# Commands

Claude Code merged custom slash commands into **skills**: a skill directory `.claude/skills/<name>/SKILL.md` creates the
slash command `/<name>`. Legacy `.claude/commands/*.md` files still work but have fewer features, so this framework does
not use them. Claude Code only discovers `.claude/skills/`, `.claude/agents/` etc.; this root `commands/` folder is
documentation only.

| Command | Skill directory | Purpose |
| :- | :- | :- |
| `/build-software` | `.claude/skills/build-software` | Full SDLC |
| `/design-software` | `.claude/skills/design-software` | Phases 1–5 (design only) |
| `/analyse-requirements` | `.claude/skills/analyse-requirements` | Requirements, stories, traceability |
| `/design-database` | `.claude/skills/design-database` | ERD, schema, migrations |
| `/design-api` | `.claude/skills/design-api` | REST design + OpenAPI |
| `/implement-feature` | `.claude/skills/implement-feature` | Feature workflow |
| `/run-tests` | `.claude/skills/run-tests` | Run real tests, report evidence |
| `/review-code` | `.claude/skills/review-code` | Independent review |
| `/security-audit` | `.claude/skills/security-audit` | Security assessment |
| `/fix-defects` | `.claude/skills/fix-defects` | Defect remediation |
| `/refactor` | `.claude/skills/refactor` | Safe refactoring |
| `/generate-documentation` | `.claude/skills/generate-documentation` | Documentation |
| `/prepare-release` | `.claude/skills/prepare-release` | Release package + go/no-go |
| `/production-readiness` | `.claude/skills/production-readiness` | Final readiness verdict |
| `/project-health` | `.claude/skills/project-health` | Health check |

All `/…` entry points (except `/security-audit`) are `disable-model-invocation: true`: they run only when you type them.
