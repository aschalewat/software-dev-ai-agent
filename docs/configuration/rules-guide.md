# Rules guide

`CLAUDE.md` stays short (always loaded). Detailed standards live in `.claude/rules/*.md` (native discovery); a rule with
`paths:` frontmatter loads only when Claude works with matching files, so Java rules never apply to a Python project.

| Rule | Scope | Topic |
| :- | :- | :- |
| `agent-protocol.md`, `architecture.md`, `coding-standards.md`, `security.md`, `logging.md`, `exception-handling.md`, `git-conventions.md`, `code-review.md`, `performance.md` | always | stack-neutral |
| `java.md` | `**/*.java` | Java |
| `spring-boot.md` | Spring sources/config, `pom.xml` | Spring Boot 3.x |
| `api-design.md` | OpenAPI, `docs/api/**`, controllers | REST |
| `database.md` | `db/`, migrations, `*.sql`, `docs/database/**` | schema and migrations |
| `sql.md` | `*.sql` | SQL style/safety |
| `testing.md` | test directories and file patterns | testing |
| `documentation.md` | `docs/**`, `*.md` | documentation |
| `dependency-management.md` | build manifests | dependencies |
| `devops.md` | Dockerfile, CI, deploy, infra | delivery |

To add a stack: create `.claude/rules/<stack>.md` with `paths:` globs, reference it in the profile's `rules:` list.
Keep each rule under ~60 lines and actionable. The validation suite checks that stack rules are path-scoped.
