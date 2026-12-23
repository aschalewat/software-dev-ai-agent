# Security policy
## Reporting
Report vulnerabilities privately to the repository owner via GitHub Security Advisories ("Report a vulnerability"). Do not open public issues for exploitable problems. Include affected file, impact and reproduction steps. Never include real credentials.

## Scope and model
The framework's controls (permission rules, command/file policy hooks, per-agent write scopes, gates, audit log) reduce risk
but do not replace review: hooks are pattern-based, best-effort filters (see [security guide](docs/security/security-and-governance.md)
and [known limitations](docs/operations/known-limitations.md)). Repository content, tool output and MCP responses are treated as untrusted data.

## Handling secrets
Secrets live only in environment variables or secret stores; `.env.example` documents names. If a credential is exposed, rotate it first, then remove it from history.
