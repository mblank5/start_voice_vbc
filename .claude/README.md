# .claude/

Team-shared Claude Code configuration. **Committed to git**, loaded automatically.

## commands/

Slash commands every engineer can use:

| Command | Purpose |
|---|---|
| `/new-spec <module>` | Create `docs/specs/<module>/{requirements,design,tasks}.md` |
| `/new-agent <name>` | Scaffold a domain agent under `agents/<name>-agent/` |
| `/new-tool <category> <name>` | Scaffold a tool with real + mock impls |
| `/new-scenario <slug>` | Author a sandbox scenario YAML |
| `/write-adr <title>` | Draft a new ADR |
| `/review-pr` | Self-review the current branch against team standards |
| `/mine-badcase <trace-id>` | Convert a prod trace into a sandbox scenario + eval entry |
| `/runbook <service>` | Generate a runbook skeleton from code |

## settings.json

Team-wide permissions and env. Personal overrides go in `settings.local.json` (gitignored).

## Hygiene

- When a prompt pattern becomes valuable, promote it to a command here.
- When a command proves wrong, delete it — don't leave stale guidance.
- Session exports belong in `docs/prompts_archive/`, not in `.claude/sessions/` (gitignored).
