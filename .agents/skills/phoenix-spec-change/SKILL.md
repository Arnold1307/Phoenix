---
name: phoenix-spec-change
description: Use when editing Phoenix incident, post-incident learning, workflow, event, or architecture specifications.
---

# Phoenix spec change

Read [the engineering guide](../../../docs/engineering-guide.md) and all four documents under [`specs/`](../../../specs/).

## Checklist

1. Confirm the change belongs to incident handling, post-incident review, or organizational learning.
2. Preserve requirement IDs and update dependent interfaces/events and architecture.
3. Make ownership, transitions, and outcomes explicit without assuming an operational process not in the specs.
4. Use synthetic examples only; do not insert real incident, personal, or on-call data. Label unresolved privacy/process questions.
5. Compare each claim with `src/` and the README section "Grenzen": the specs describe more than the code does. Run `pytest`, `python demo/run_demo.py` and `git diff --check`, and check Markdown links.

