# Runbooks

One file per service. Required before a service ships to prod. Reviewed annually.

Use `/runbook <service>` to scaffold from `_template/runbook.md` with auto-fill of
derivable bits (entrypoint, env vars, ports). You fill in the SLO, alerts, failures,
and recovery procedures.

## Status

Phase 0 — template only. Per-service runbooks get filled as each service's spec reaches
milestone M4 (Hardening) in `docs/specs/<service>/tasks.md`.
