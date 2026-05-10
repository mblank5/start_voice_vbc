---
description: Draft a new Architecture Decision Record under docs/adr/
argument-hint: <short-title>
---

Draft a new ADR titled `$ARGUMENTS`.

Steps:
1. Find the highest existing ADR number under `docs/adr/` (files follow `NNNN-kebab-title.md`).
2. Assign the next number (zero-padded to 4 digits).
3. Create `docs/adr/<NNNN>-<kebab-case-of-$ARGUMENTS>.md` with this structure:

```markdown
# ADR <NNNN>: <Title>

- Status: Proposed
- Date: <today YYYY-MM-DD>
- Deciders: <ask me>
- Supersedes / Superseded-by: —

## Context

<describe the problem or force that prompted this decision>

## Options considered

### Option A — <name>
- Pros:
- Cons:

### Option B — <name>
- Pros:
- Cons:

### Option C — <name>
- Pros:
- Cons:

## Decision

<chosen option and one-paragraph justification>

## Consequences

- Positive:
- Negative:
- Follow-ups: <specs / code changes this ADR triggers>

## References

- <links to relevant specs, issues, external docs>
```

4. Interview me to fill the sections. Do not invent content.
5. Leave Status as `Proposed`. Remind me it flips to `Accepted` only after team review in PR.
