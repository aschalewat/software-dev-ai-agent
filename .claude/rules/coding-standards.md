# Coding standards (language-neutral)

- Follow the active technology profile (`config/technology-profiles/`) and the repository's existing style first.
- Small cohesive units; single responsibility; no duplicated logic; names reveal intent.
- Apply SOLID and a design pattern only when it removes real complexity.
- Validate input at boundaries; never trust external data; fail fast with clear errors.
- No dead code, commented-out code, or TODOs without a tracked issue.
- No hard-coded configuration, credentials or environment-specific values.
- Public behaviour is covered by tests written in the same change.
- Language-specific conventions live in path-scoped rules (e.g. `java.md`) and apply only to matching files.
