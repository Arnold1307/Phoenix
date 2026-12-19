# Agent instructions

Read [the engineering guide](docs/engineering-guide.md) and the four specifications before editing Phoenix.

- Treat incident workflows as proposed design unless implementation evidence exists.
- Preserve traceability across requirements, events/interfaces, and architecture.
- Do not add real incident details, personal information, on-call schedules, or operational claims without an approved source.
- Keep privacy-sensitive data and unresolved process decisions explicit.
- Validate links and run `git diff --check`; do not claim runtime tests.

Use the [Phoenix spec-change skill](.agents/skills/phoenix-spec-change/SKILL.md) and [read-only reviewer](.agents/agents/phoenix-spec-reviewer.md).

