"""LLM 工厂。按环境 / CLI 选择 Mock 或真实 LLM 后端。

设计同 ADR-0002：agent 代码只依赖 LLMClient 抽象；启动时一行绑定。
"""

from __future__ import annotations

import os
from typing import Literal

import structlog

from packages.core.llm_client import LLMClient

_log = structlog.get_logger(__name__)

LLMKind = Literal["mock", "longcat", "auto"]


def build_llm(kind: LLMKind = "auto") -> LLMClient:
    """按 kind 构造 LLMClient。

    - `mock`：规则驱动，零网络，确定性 —— 用于 CI / 单元测试。
    - `longcat`：调 LongCat 官方 OpenAI 兼容接口。需要 `LONGCAT_API_KEY`。
    - `auto`：`VOICE_VBC_LLM` env 优先；否则看 `LONGCAT_API_KEY` 是否存在；
      都没有就 fallback 到 mock。
    """
    resolved = kind
    if kind == "auto":
        env_choice = os.environ.get("VOICE_VBC_LLM", "").strip().lower()
        if env_choice in ("mock", "longcat"):
            resolved = env_choice  # type: ignore[assignment]
        elif os.environ.get("LONGCAT_API_KEY"):
            resolved = "longcat"
        else:
            resolved = "mock"

    if resolved == "longcat":
        # 延迟 import：避免 mock-only 运行时加载 httpx。
        from packages.core.llm_clients.longcat import LongCatClient

        _log.info("llm_backend_selected", backend="longcat")
        return LongCatClient()

    from sandbox.mock_llm import MockLLMClient

    _log.info("llm_backend_selected", backend="mock")
    return MockLLMClient()
