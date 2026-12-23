# Git conventions

- Never commit to protected branches (`main`, `master`, `develop`, `release/*`, `production`); work on `feature/`, `fix/`, `chore/`, `claude/` branches.
- Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `ci:`); imperative subject ≤72 chars; body explains why.
- Small atomic commits; one logical change each; tests with the code they cover.
- Never force-push, rewrite shared history, `git clean`, or `reset --hard` without explicit human approval.
- Never commit secrets, `.env`, `settings.local.json`, build output or large binaries.
- Merging and pushing to shared branches is a human decision; open a pull request instead.
- Parallel agent work uses separate git worktrees or disjoint file sets.
