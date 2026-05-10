"""Prompt rendering. Uses `str.format_map` — fast, zero external deps, predictable.

We deliberately avoid Jinja on the hot path: it's 10-100x slower to render and invites logic
inside templates, which `templates are data` prohibits.
"""

from __future__ import annotations

from typing import Any

from packages.prompts.template import PromptTemplate


class PromptRenderError(ValueError):
    pass


class _StrictMapping(dict[str, Any]):
    """format_map mapping that raises on any missing key."""

    def __missing__(self, key: str) -> Any:
        msg = f"missing required variable: {key!r}"
        raise PromptRenderError(msg)


def render(template: PromptTemplate, variables: dict[str, Any]) -> str:
    """Render a template. Validates required inputs, rejects unknowns, raises on mismatch."""

    declared = {inp.name for inp in template.inputs}
    provided = set(variables)

    missing = declared - provided
    if missing:
        msg = f"{template.fqid}: missing inputs {sorted(missing)}"
        raise PromptRenderError(msg)

    extra = provided - declared
    if extra:
        msg = f"{template.fqid}: unknown inputs {sorted(extra)} (all inputs must be declared)"
        raise PromptRenderError(msg)

    try:
        return template.template.format_map(_StrictMapping(variables))
    except PromptRenderError:
        raise
    except KeyError as e:
        msg = f"{template.fqid}: template references undeclared variable {e!s}"
        raise PromptRenderError(msg) from e
