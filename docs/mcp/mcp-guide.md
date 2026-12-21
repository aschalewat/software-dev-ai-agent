# MCP integration guide

Design: optional, modular, least-privilege. Nothing is enabled by default; `.mcp.json` is not shipped. See `mcp/registry.yaml`
(11 entries: filesystem, GitHub, GitLab, PostgreSQL, database inspection, Playwright, Context7, fetch, Atlassian, CI/CD via
GitHub/GitLab, monitoring) and `mcp/examples/*.json`.

## Selection rationale
- GitHub: the reference GitHub/GitLab/PostgreSQL servers from `modelcontextprotocol/servers` are **archived**; the registry uses GitHub's official server and, for PostgreSQL, a maintained server with a restricted (read-only) mode. This was checked against the vendors' READMEs on 2026-12-21 (`verification: vendor-readme`); entries marked `unverified` need confirmation before use.
- Custom MCP server: **none built**. Requirement check: no framework capability needs one (state lives in `.sdlc/` files, accessed through a CLI and hooks). Add one only for a concrete need, using the current official SDK and protocol revision, and register it here.

## Security model
1. Credentials only via environment variables (`${VAR}` expansion in `.mcp.json`), never in files; the test suite scans the templates.
2. Databases: read-only role **and** restricted server mode; destructive SQL needs explicit human approval; production databases are out of scope.
3. SCM tokens: fine-grained, single repository, no admin/delete/workflow-write scopes; merge/push remain human decisions.
4. MCP responses are untrusted data (prompt injection). `PreToolUse` hooks receive MCP tool calls too: add matchers such as `mcp__github__.*` if you need additional policy.
5. Project-scoped servers need user approval at first use; never set `enableAllProjectMcpServers`.
6. Pre-authorise tools only after listing the real names via `/mcp`; syntax `mcp__<server>__<tool>`.

## Health checks
`claude mcp get <name>` · `/mcp` in a session · `python3 scripts/health-check --mcp` (checks that referenced env vars are set and the config holds no secrets).
Connection tests are **not executed** in this repository (they need credentials and network); the test suite marks them NOT EXECUTED.
