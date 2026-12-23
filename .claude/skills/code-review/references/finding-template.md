# Finding template (all fields mandatory)

```markdown
### F-001 — <short title>
- **Severity:** CRITICAL | HIGH | MEDIUM | LOW | INFORMATIONAL
- **Status:** confirmed | suspected
- **Location:** `path/to/File.java:123` (and related locations)
- **Description:** what is wrong, in one paragraph.
- **Technical impact:** what can happen (data loss, privilege escalation, outage, wrong result, maintainability cost) and under which conditions.
- **Evidence:** quoted code, command output, failing test or trace that demonstrates it.
- **Recommended remediation:** the concrete change (not "improve this"); mention a regression test.
- **References:** requirement/ADR/CWE/OWASP ids if relevant.
```
