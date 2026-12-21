---
paths:
  - "docs/**"
  - "**/*.md"
---
# Documentation rules

- Docs live next to the code they describe and change in the same pull request.
- Use the templates in `templates/`; diagrams as Mermaid so they diff cleanly.
- Every doc states audience, purpose, last-reviewed date and owner. Prefer task-oriented structure (how-to, reference, explanation).
- Installation/run instructions must be copy-paste executable and tested.
- Never document secrets; reference variable names only. Mark unverified statements explicitly.
- Relative links must resolve (`scripts/validate-framework` checks the framework's own docs).
