# Maturity assessment (as of the first release candidate)

Levels: **Implemented** (files exist) · **Configuration validated** (parsed/schema-checked) · **Locally tested** (executed in tests here) ·
**Integration tested** (end to end in a real environment) · **Operationally verified** (used in production-like conditions) · **Not tested**.

| Area | Implemented | Config validated | Locally tested | Integration tested | Operationally verified |
| :- | :- | :- | :- | :- | :- |
| Agents (13) | ✅ | ✅ frontmatter + tool/scope rules | ✅ structural tests | ❌ no live delegation run | ❌ |
| Rules (18) | ✅ | ✅ path scoping | ✅ | ❌ | ❌ |
| Skills (39) | ✅ | ✅ structure + references | ✅ bundled scripts | ❌ | ❌ |
| Settings / permissions | ✅ | ✅ (also parsed by Claude Code 2.1.353) | ✅ rule-shape tests | ❌ | ❌ |
| Hooks (14 scripts) | ✅ | ✅ events/timeouts/paths | ✅ simulated payloads | ❌ live session | ❌ |
| `scripts/sdlc` ledger, gates, evidence, report | ✅ | ✅ | ✅ unit + flow tests | ❌ | ❌ |
| Quality gates G1–G7 | ✅ | ✅ | ✅ incl. stop-hook enforcement | ❌ | ❌ |
| Audit logging + redaction | ✅ | ✅ | ✅ | ❌ | ❌ |
| MCP registry / templates | ✅ | ✅ JSON/YAML, no secrets | ✅ static | ❌ **Not tested** (connections) | ❌ |
| Java Enterprise profile | ✅ | ✅ | ❌ no sample app built | ❌ **Not tested** | ❌ |
| Other profiles | ✅ skeleton | ✅ | ❌ | ❌ **Not tested** | ❌ |
| Docker / CI templates | ✅ | ✅ YAML parse | ❌ not built/run | ❌ **Not tested** | ❌ |
| Documentation | ✅ | ✅ links, coverage | ✅ | — | ❌ |

## Verdict
The framework is a **validated, locally tested release candidate**. It is **not** claimed production-ready: live-session behaviour,
MCP connectivity and the Java toolchain path need an integration run (recommended first exercise: `/design-software` then `/implement-feature`
on a small sample service, followed by a review of `.sdlc/audit/audit.jsonl`). See [known limitations](known-limitations.md).
