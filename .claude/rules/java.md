---
paths:
  - "**/*.java"
---
# Java rules (loaded only for Java files)

- Target the Java version in the profile (default 17+). Use records, sealed types, `var` for obvious local types, text blocks where they help.
- Constructor injection; fields `final`; avoid static mutable state; prefer immutability.
- Use `Optional` for return values only; never return `null` collections.
- Equals/hashCode consistent; never override one without the other; avoid Lombok `@Data` on JPA entities.
- try-with-resources for every `AutoCloseable`; never swallow `InterruptedException` (restore the interrupt flag).
- Use `java.time`, `BigDecimal` for money, `UUID`/sequence IDs; no `Date`/`Calendar`.
- Package by feature, not by layer type, once a module exceeds ~15 classes.
- Static analysis: compile with `-Xlint:all`; keep Checkstyle/SpotBugs/PMD clean when configured.
