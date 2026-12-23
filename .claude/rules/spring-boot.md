---
paths:
  - "**/src/main/java/**/*.java"
  - "**/application*.yml"
  - "**/application*.properties"
  - "**/pom.xml"
---
# Spring Boot rules (Java Enterprise profile)

- Spring Boot 3.x+, `jakarta.*` namespace. Controllers thin; business logic in `@Service`; persistence in repositories.
- Configuration via typed `@ConfigurationProperties`; environment-specific values from env vars / profiles, never committed secrets.
- Transactions: `@Transactional` on service methods (not controllers/repositories); `readOnly = true` for queries; keep transactions short; no remote calls inside them.
- Never expose JPA entities through the API; map to DTOs (records) with MapStruct or explicit mappers.
- Validate with Bean Validation (`@Valid`) at controllers; central `@RestControllerAdvice` with RFC 9457 `ProblemDetail`.
- JPA: `FetchType.LAZY`, avoid N+1 (`@EntityGraph`/join fetch), `spring.jpa.open-in-view=false`, `ddl-auto=validate`; schema via Flyway only.
- Actuator: expose only `health`, `info`, `metrics`/`prometheus` as required; secure the rest.
- Security: Spring Security 6 `SecurityFilterChain`, deny-by-default, method security for authorisation, BCrypt/Argon2 for passwords.
