# Specs

One subdirectory per module. Inside each: `requirements.md`, `design.md`, `tasks.md`.

## Workflow

1. Run `/new-spec <module>` — copies `_template/` → `docs/specs/<module>/`, fills
   `requirements.md` interactively.
2. Open a PR tagged `spec:<module>`. Team reviews requirements only.
3. After merge, fill `design.md` and open another PR.
4. After design merge, fill `tasks.md` and start implementing.

This three-step flow is deliberate: reviewing a 500-line design on top of fuzzy
requirements is how teams ship the wrong thing.

## Current specs

Each agent and each major service should have a spec entry here. Phase 0 ships the
template only — specs are filled in by the owning teams.

- `system-agent/` — (TODO)
- `nav-agent/` — (TODO)
- `vehicle-agent/` — (TODO)
- `music-agent/` — (TODO)
- `wiki-agent/` — (TODO)
- `memory-agent/` — (TODO)
- `manual-qa-agent/` — (TODO)
- `tool-registry/` — (TODO)
- `state-center/` — (TODO)
- `prompt-center/` — (TODO)
