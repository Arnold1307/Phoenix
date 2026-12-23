# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and the four specifications before editing Phoenix.

- Code lives in `src/phoenix/`, tests in `tests/`. The specs describe a wider target; the README section "Grenzen" lists what is missing. Keep it truthful.
- Preserve traceability across requirements, events/interfaces, and architecture.
- Do not add real incident details, personal information, on-call schedules, or operational claims without an approved source.
- Keep privacy-sensitive data and unresolved process decisions explicit.
- Run `pytest`, `python demo/run_demo.py` and `git diff --check`; validate Markdown links.

Use the [Phoenix spec-change skill](.agents/skills/phoenix-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/phoenix-spec-reviewer.md).
