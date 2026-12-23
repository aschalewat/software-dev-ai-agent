# OWASP Top 10 (2021) checklist — record finding / not-applicable (reason) / NOT ASSESSED for each

| ID | Category | Check |
| :- | :- | :- |
| A01 | Broken Access Control | Deny by default; authZ on every endpoint/object (IDOR); CORS; path traversal; role checks server-side |
| A02 | Cryptographic Failures | TLS everywhere; strong password hashing; no hard-coded keys; sensitive data encrypted at rest; no weak algorithms |
| A03 | Injection | Parameterised queries/ORM binds; command/LDAP/NoSQL/template injection; XSS output encoding; input validation |
| A04 | Insecure Design | Threat model exists; abuse cases; rate limiting; business-logic limits; secure defaults |
| A05 | Security Misconfiguration | Debug off; default creds; verbose errors; security headers; unnecessary endpoints (actuator); container hardening |
| A06 | Vulnerable Components | Dependency scan evidence; supported versions; SBOM; pinned versions |
| A07 | Identification & Authentication Failures | MFA option; session/JWT handling (expiry, rotation, revocation); brute-force protection; password policy |
| A08 | Software & Data Integrity | Signed artifacts; CI pipeline integrity; unsafe deserialisation; pinned actions; update mechanism |
| A09 | Logging & Monitoring Failures | Security events logged; no secrets in logs; alerting; audit trail |
| A10 | SSRF | Outbound URL allow-lists; metadata endpoint blocked; URL parsing |

Additional: CSRF (cookie sessions), clickjacking, file upload, mass assignment, GraphQL/introspection, multi-tenancy isolation.
