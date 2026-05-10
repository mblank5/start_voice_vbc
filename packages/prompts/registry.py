"""Prompt registry. Loads and resolves prompts by id (optionally pinned to a version).

Loading strategy:
- At startup: scan `templates/**/*.yaml`, parse, validate, index by (id, version).
- Runtime: `get(id, version=None)` returns the latest version if unpinned.
- Hot reload: `reload()` rebuilds the index atomically.

Performance:
- YAML parsed once; cached.
- Rendering reuses `str.format_map` (no Jinja).
- Thread-safe for reads after `load()`; writes (reload) atomically swap the dict.
"""

from __future__ import annotations

import pathlib
from typing import Any

import yaml

from packages.prompts.template import PromptTemplate

_DEFAULT_TEMPLATES_DIR = pathlib.Path(__file__).parent / "templates"


class PromptNotFound(KeyError):
    pass


class PromptRegistry:
    __slots__ = ("_by_id", "_root")

    def __init__(self, root: pathlib.Path) -> None:
        self._root = root
        # (id, version) -> PromptTemplate
        self._by_id: dict[tuple[str, str], PromptTemplate] = {}

    def load(self) -> None:
        index: dict[tuple[str, str], PromptTemplate] = {}
        for path in self._root.rglob("*.yaml"):
            data: dict[str, Any] = yaml.safe_load(path.read_text()) or {}
            tmpl = PromptTemplate.model_validate(data)
            key = (tmpl.id, tmpl.version)
            if key in index:
                msg = f"duplicate prompt {tmpl.fqid} (seen at {path})"
                raise ValueError(msg)
            index[key] = tmpl
        # Atomic swap.
        self._by_id = index

    def reload(self) -> None:
        self.load()

    def get(self, id: str, version: str | None = None) -> PromptTemplate:
        if version is not None:
            tmpl = self._by_id.get((id, version))
            if tmpl is None:
                msg = f"{id}@{version}"
                raise PromptNotFound(msg)
            return tmpl
        # Latest by semver string comparison. Works for our 0-padded semver; revisit if we
        # ever exceed 9 in any component (unlikely; we bump often).
        candidates = [t for (pid, _), t in self._by_id.items() if pid == id]
        if not candidates:
            msg = id
            raise PromptNotFound(msg)
        return max(candidates, key=lambda t: tuple(int(x) for x in t.version.split(".")))

    def all(self) -> list[PromptTemplate]:
        return list(self._by_id.values())


def load_default_registry() -> PromptRegistry:
    reg = PromptRegistry(_DEFAULT_TEMPLATES_DIR)
    reg.load()
    return reg
