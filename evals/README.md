# Evals

Offline, deterministic evals for the framework. They need no API key, no network and no model calls.

```bash
python3 -m pip install -r requirements-dev.txt
python3 evals/run_evals.py            # all cases + grader self-tests
python3 evals/run_evals.py --case fix-defects-from-review
python3 evals/run_evals.py --json
```

## What is checked
- `cases/*.json`: golden cases derived from `examples/requests/`. Each case checks that the request invokes
  an existing entry skill, which points at an existing workflow; that the profile exists; that every expected
  specialist exists, cannot spawn agents and is reachable from the skill, workflow or orchestrator; and that
  rules for other stacks stay path-scoped.
- Each case also replays its task plan through `scripts/sdlc` in a temp directory: dependency ordering,
  lifecycle transitions, and that `gate check` fails when no evidence exists.
- `graders.py` + `golden/`: graders for the task-brief and specialist reply formats from
  `.claude/rules/agent-protocol.md`, with good and bad golden samples (`golden/manifest.json`).
  Use `graders.grade_reply` / `grade_brief` on real transcripts.

## What is not checked
These evals do not run the agents, so they say nothing about output quality. For that, run a case for real and
score it with `rubric.md`.

## Adding a case
Copy a file in `cases/`, point `source` at a request in `examples/requests/`, list the agents the flow should use
and the task plan with its expected ready sets.
