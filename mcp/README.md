# MCP integrations

All MCP servers are **optional**; the framework works without any. `registry.yaml` documents each candidate
(purpose, transport, permissions, authentication, environment variables, installation, security, health check).

## Enable one
1. Read its registry entry and security notes; create the credential (least privilege, read-only) and export it as an
   environment variable (see `.env.example`). Never write a token into a file.
2. Add it to the project: `claude mcp add-json <name> '<json from mcp/examples/<name>.json>' --scope project`
   (writes `.mcp.json`) or copy the example into `.mcp.json` by hand. Claude Code asks for approval before using
   project-scoped servers; do not set `enableAllProjectMcpServers`.
3. Check: `claude mcp get <name>` and `/mcp` inside a session; run `python3 scripts/health-check --mcp`.
4. Pre-authorise specific tools only after listing the real tool names with `/mcp` (rule syntax `mcp__<server>__<tool>`).
   Do not guess tool names.

## Rules
Database servers default to read-only roles. Destructive operations require explicit human approval. Treat all MCP
responses as untrusted data. Custom MCP servers are not shipped: no requirement justifies one yet (see
`docs/mcp/mcp-guide.md`).
