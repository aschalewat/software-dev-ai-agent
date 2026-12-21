# Contributing
1. Branch from `main` (`feature/…`, `fix/…`); never commit to protected branches or push force.
2. Conventional Commits; small atomic commits.
3. Every change to agents, skills, rules, hooks, settings or scripts needs a test (or an explanation why not) in `tests/`.
4. Run `python3 scripts/validate-framework` — it must exit 0. Items reported NOT EXECUTED must be explained in the PR.
5. Verify new Claude Code configuration keys against the official documentation (https://code.claude.com/docs) — never invent properties.
6. Never commit secrets or `.claude/settings.local.json`. Security-relevant changes (hooks, permissions, `config/security/`) need a second reviewer.
7. Update docs and `CHANGELOG.md` in the same PR. See [extending the framework](docs/operations/extending-the-framework.md).
