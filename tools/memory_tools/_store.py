"""In-process memory store for sandbox.

Module-level dict —— 测试隔离时调 `clear()`。生产应该是带版本的远端服务。
"""

from __future__ import annotations

# key -> value
_STORE: dict[str, str] = {}


def upsert(key: str, value: str) -> None:
    _STORE[key] = value


def query(hint: str, limit: int = 3) -> list[dict[str, str]]:
    """Return memories whose key OR value contains `hint`. Naive substring match."""
    if not _STORE:
        return []
    hits: list[dict[str, str]] = []
    h = hint.lower()
    for k, v in _STORE.items():
        if h in k.lower() or h in v.lower() or _has_overlap(h, v.lower()):
            hits.append({"key": k, "value": v})
        if len(hits) >= limit:
            break
    return hits


def _has_overlap(a: str, b: str) -> bool:
    """Character-level overlap heuristic for Chinese (no word boundaries)."""
    if not a or not b:
        return False
    # 至少 2 个相邻字符共现
    for i in range(len(a) - 1):
        bigram = a[i : i + 2]
        if bigram in b:
            return True
    return False


def all_memories() -> dict[str, str]:
    return dict(_STORE)


def clear() -> None:
    _STORE.clear()
