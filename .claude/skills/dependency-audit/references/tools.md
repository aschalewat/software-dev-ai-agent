# Dependency audit commands (use only what is installed; record each run as evidence)

| Ecosystem | Inventory | Vulnerabilities | Outdated / licences |
| :- | :- | :- | :- |
| Maven | `mvn -B dependency:tree` | `mvn -B org.owasp:dependency-check-maven:check` (needs NVD data/API key via env var `NVD_API_KEY`) | `mvn -B versions:display-dependency-updates`; `mvn -B license:aggregate-third-party-report` |
| Gradle | `gradle dependencies` | OWASP dependency-check Gradle plugin | `gradle dependencyUpdates` (ben-manes plugin) |
| npm | `npm ls --all` | `npm audit --json` | `npm outdated`; `npx license-checker --summary` |
| Python | `pip list` / `pip freeze` | `pip-audit -r requirements.txt` | `pip list --outdated` |
| Go | `go list -m all` | `govulncheck ./...` | `go list -u -m all` |
| Any | `trivy fs --scanners vuln,license .` | `osv-scanner -r .` | `syft . -o cyclonedx-json` (SBOM) |

Offline or blocked advisory feeds → report **NOT EXECUTED** with the error; never state "no vulnerabilities" without a successful scan.
