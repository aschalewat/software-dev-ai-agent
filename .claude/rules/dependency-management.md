---
paths:
  - "**/pom.xml"
  - "**/build.gradle*"
  - "**/package.json"
  - "**/package-lock.json"
  - "**/requirements*.txt"
  - "**/pyproject.toml"
  - "**/go.mod"
---
# Dependency management rules

- Add a dependency only with a stated need; prefer the standard library or an existing dependency.
- Pin versions (lock files committed); use BOM/dependency management for families (Spring Boot BOM).
- Check licence compatibility, maintenance status and known vulnerabilities before adding.
- Run the dependency audit (`.claude/skills/dependency-audit`) on every change and before release.
- Do not install packages from unvetted registries; do not run install scripts from unknown sources.
