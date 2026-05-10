# agents/

Each subdirectory is one agent. Seven agents total:

| Agent | Role |
|---|---|
| `system_agent` | Planner + composer. The single orchestrator. |
| `nav_agent` | Navigation (simple + complex + multi-turn). |
| `vehicle_agent` | Vehicle control with state awareness + active clarification. |
| `music_agent` | Music playback + preference-driven content. |
| `wiki_agent` | Knowledge Q&A: LLM / web search / fuzzy geo. |
| `memory_agent` | Long-term + episodic memory. |
| `manual_qa_agent` | Owner's manual RAG + live state Q&A. |

## Conventions

- Every agent inherits `BaseAgent` and sets `AGENT_ID: ClassVar[AgentId]`.
- Every agent subscribes to a list of tools via `tools_menu.TOOLS`. Unsubscribed tools are
  invisible to the agent at runtime.
- Every agent has its own `CLAUDE.md` scoping behavior + latency budget + forbidden patterns.
- Each agent's spec (`docs/specs/<agent>/`) owns requirements/design/tasks.

## Directory naming

Both directories and Python modules use snake_case (`system_agent`). This avoids Python's
hyphen-import problem. References in documentation may informally use `system-agent` for
readability — they point to the same thing.
