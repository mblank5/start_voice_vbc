# Prompts archive

Where we keep the **interesting** Claude Code / GLM-4.5 sessions that produced key designs
or solved hard bugs. One file per session. Format: `YYYY-MM-DD-<topic>.md`.

## Why keep them

- Onboarding: new hires can read how decisions were actually made.
- Debugging: if a bug traces back to a vibe-coded change, the prompt is the audit trail.
- Learning: patterns that worked become `/slash-commands` in `.claude/commands/`.

## What to archive

- Sessions that led to an accepted ADR.
- Sessions that introduced a new agent, tool, or scenario.
- Sessions where the model's output was surprisingly good or surprisingly bad.
- Sessions that produced a prompt-engineering insight we want to remember.

## What NOT to archive

- Every routine session. Noise drowns signal.
- Sessions containing secrets, PII, or production trace payloads with user data.

## File structure

```markdown
# <topic> — <date>

- Contributor: <name>
- Related PR / ADR / spec: <links>
- Model: claude-code + glm-4.5
- Outcome: <1–3 sentences on what shipped>

## Prompt
<paste the prompt or the relevant excerpt>

## Key exchanges
<paste the pivotal 1–3 turns, not the whole session>

## Takeaways
- <bullet>
- <bullet>
```

## Privacy & safety

Redact:
- User utterances from real vehicles
- Internal URLs (keep structure, redact hostnames)
- Anyone's PII
