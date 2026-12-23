# Example: another stack (extension-point profile)
```text
python3 scripts/sdlc init --project inventory-api --profile python
claude --agent software-engineering-orchestrator
> /design-software A FastAPI inventory service with PostgreSQL. Use the python profile; Java rules must not be applied.
```
Expect: `project-discovery` recommends the profile; `.claude/rules/java.md` and `spring-boot.md` never load (path-scoped).
