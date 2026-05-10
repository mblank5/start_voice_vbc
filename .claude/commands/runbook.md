---
description: Generate a runbook skeleton for a service
argument-hint: <service-name>
---

Generate `docs/runbooks/$ARGUMENTS.md` by copying `docs/runbooks/_template/runbook.md` and filling in what is derivable from code.

Steps:
1. Verify `services/$ARGUMENTS/` exists.
2. Copy the template.
3. Auto-fill from code:
   - Entrypoint (from `services/$ARGUMENTS/pyproject.toml` or `main.py`)
   - Env vars (grep for `os.environ.get` / `os.getenv`)
   - Ports (grep for `8000` / `9000` style in config)
   - External dependencies (from `pyproject.toml` deps)
4. Leave TODO markers for:
   - SLO
   - Alert thresholds
   - Recovery procedures
   - On-call contact
5. Show me the file and ask me to fill the TODOs interactively.
