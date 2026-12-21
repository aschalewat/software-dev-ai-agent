# Technology profiles

A profile tells agents which stack, commands, tools and rules apply. Select it with
`scripts/sdlc init --profile <id>` (file name without `.yaml`). Nothing from a profile is forced on a project that
does not use it; path-scoped rules in `.claude/rules/` load only for matching files.

Schema (all keys optional except `id`, `name`, `status`):

| Key | Meaning |
| :- | :- |
| `status` | `complete` (all sections filled, exercised in examples) or `extension-point` (skeleton to be completed) |
| `versions` | configurable runtime/framework versions (override per project in `.sdlc/state/project.json`) |
| `commands` | build/test/lint/format/coverage commands; only allow-listed runners are accepted by `sdlc config set` |
| `stack` | frameworks, database, messaging, testing tools |
| `rules` | `.claude/rules/*.md` files relevant to this stack |
| `conventions` | structure and naming conventions |
| `quality` | threshold overrides for the quality gates |

Create a new profile by copying `java-enterprise.yaml`, adjusting the keys, and running `scripts/validate-framework`.
