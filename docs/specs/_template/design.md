# {{MODULE}} — Design

> Fill this after `requirements.md` is reviewed. Design is the "how" that answers the "what".
> Keep it under two pages; detail belongs in code + docstrings.

## Overview

TODO: one-paragraph summary of the approach.

## Module boundaries

What's in, what's out. Which contracts in `packages/contracts/` does this module touch?
Which it must NOT touch?

## Data flow

TODO: sequence diagram or step list. Start from the AgentRequest / ToolCall entry and end at
the reply.

## Key types

TODO: list the new pydantic models or dataclasses; point at the file.

## External dependencies

| Dep | Why | Alternative considered |
|---|---|---|
| TODO | TODO | TODO |

## Latency budget breakdown

| Substage | Target (ms) |
|---|---|
| TODO | TODO |

Sum must fit the module's allowance from ADR-0007.

## Error handling

- Which errors are recoverable vs terminal?
- Which states result in `CLARIFICATION_NEEDED` vs `FAILED` vs `REFUSED`?
- What does the agent say to the user on each class?

## Sandbox hooks

- What mock implementations are needed?
- What scenario assertions verify behavior?
- What invariants always hold (regardless of scenario)?

## Open questions

- TODO: list unresolved design choices and who's deciding.

## Out of scope

- TODO: explicit list of things this design does NOT solve.
