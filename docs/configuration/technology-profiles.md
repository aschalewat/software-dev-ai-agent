# Technology profiles guide

Profiles (`config/technology-profiles/<id>.yaml`) are selected with `scripts/sdlc init --profile <id>` and name the
commands, tools, versions and rules for a stack. See the schema in `config/technology-profiles/README.md`.

| Profile | Status | Notes |
| :- | :- | :- |
| `java-enterprise` | complete | Java 17+, Spring Boot 3.x+, Maven, PostgreSQL, Flyway, Hibernate/JPA, OpenAPI, JUnit 5, Mockito, Testcontainers, Docker, GitHub Actions / GitLab CI. Versions are configurable keys. |
| `javascript-typescript`, `nodejs`, `react`, `angular`, `python` | extension point | commands, stack and rules defined; no stack-specific skills/examples yet |
| `microservices`, `event-driven` | extension point (overlay) | combine with a language profile |
| `mulesoft` | extension point | Mule 4, MUnit, DataWeave |

Selecting a profile changes what agents are told (commands, tools, rules). It never installs software. Override versions or
commands per project with `scripts/sdlc config set commands.test "<allow-listed command>"`.

**Add a profile:** copy `java-enterprise.yaml`, change `id`/`name`/`status`, list real rule files, run `scripts/validate-framework`.
**Do not** force a profile onto a repository that uses another stack; run `project-discovery` first and let it recommend one.
