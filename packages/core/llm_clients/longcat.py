"""LongCat 真实 LLM client（OpenAI 兼容接口）。

使用 httpx.AsyncClient + 连接池，遵守 CLAUDE.md §3 性能铁律：
- 全异步
- 连接复用，不每次 new client
- orjson 解析响应
- 带显式超时（由 wall_ms 传入）

兼容接口：base_url 形如 https://api.longcat.chat/openai，会拼接 /v1/chat/completions。

支持两种模式：
- `chat()`：非流式，等完整响应。Planner 用，因为需要完整 JSON。
- `stream_chat()`：SSE 流式，逐 token 产出。Composer 用，TTS 可以边收边合成。
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator
from typing import Any

import httpx
import orjson
import structlog

from packages.core.errors import TransportError
from packages.core.llm_client import LLMClient

_log = structlog.get_logger(__name__)


class LongCatClient(LLMClient):
    """LongCat 官方 OpenAI-兼容接口。单实例复用连接池。"""

    __slots__ = ("_base_url", "_client", "_default_model", "_timeout_s")

    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        model: str | None = None,
        timeout_s: float = 30.0,
    ) -> None:
        self._base_url = (
            base_url
            or os.environ.get("LONGCAT_API_URL")
            or "https://api.longcat.chat/openai"
        ).rstrip("/")
        self._default_model = (
            model
            or os.environ.get("LONGCAT_MODEL")
            or "LongCat-Flash-Chat-2602-Exp"
        )
        resolved_key = api_key or os.environ.get("LONGCAT_API_KEY") or ""
        if not resolved_key:
            msg = "LongCat API key not provided (arg or LONGCAT_API_KEY env)"
            raise ValueError(msg)
        self._timeout_s = timeout_s
        # 单实例长活的异步 client，HTTP/2 开启便于长连接复用。
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={
                "Authorization": f"Bearer {resolved_key}",
                "Content-Type": "application/json",
            },
            timeout=httpx.Timeout(timeout_s),
            limits=httpx.Limits(max_connections=32, max_keepalive_connections=16),
        )

    def _build_payload(self, messages: list[dict], stream: bool, kwargs: dict) -> dict[str, Any]:
        """构建 OpenAI 兼容的 chat/completions payload。"""
        model = kwargs.pop("model", self._default_model)
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": stream,
        }
        for k in ("temperature", "max_tokens", "top_p", "response_format"):
            if k in kwargs:
                payload[k] = kwargs[k]
        return payload

    async def chat(self, messages: list[dict], **kwargs: Any) -> str:
        payload = self._build_payload(messages, stream=False, kwargs=kwargs)
        body = orjson.dumps(payload)
        try:
            resp = await self._client.post("/v1/chat/completions", content=body)
        except httpx.HTTPError as e:
            _log.exception("longcat_http_failed", error=repr(e))
            raise TransportError(f"LongCat request failed: {e!r}") from e

        if resp.status_code >= 400:
            _log.warning(
                "longcat_non_2xx",
                status=resp.status_code,
                body_preview=resp.text[:200],
            )
            raise TransportError(f"LongCat returned {resp.status_code}: {resp.text[:200]}")

        data = orjson.loads(resp.content)
        try:
            content: str = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            _log.exception("longcat_response_shape_error", body_preview=resp.text[:200])
            raise TransportError(f"LongCat unexpected response shape: {e!r}") from e

        return content

    async def stream_chat(
        self, messages: list[dict], **kwargs: Any
    ) -> AsyncIterator[str]:
        """SSE 流式 chat。yield 每个 chunk 的 delta.content（已是 string）。

        SSE 协议：
            data: {"choices":[{"delta":{"content":"你"},"index":0}]}
            data: {"choices":[{"delta":{"content":"好"},"index":0}]}
            data: [DONE]
        遇到 [DONE] 或空行结束。错误返回 TransportError。
        """
        payload = self._build_payload(messages, stream=True, kwargs=kwargs)
        body = orjson.dumps(payload)
        try:
            async with self._client.stream(
                "POST",
                "/v1/chat/completions",
                content=body,
            ) as resp:
                if resp.status_code >= 400:
                    text = await resp.aread()
                    msg = f"LongCat stream returned {resp.status_code}: {text[:200]!r}"
                    raise TransportError(msg)

                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    payload_str = line[5:].strip()
                    if not payload_str:
                        continue
                    if payload_str == "[DONE]":
                        return
                    try:
                        chunk = orjson.loads(payload_str)
                    except orjson.JSONDecodeError:
                        # 个别空 keep-alive 行，跳过。
                        continue
                    try:
                        delta = chunk["choices"][0].get("delta", {})
                    except (KeyError, IndexError, TypeError):
                        continue
                    piece = delta.get("content")
                    if piece:
                        yield piece
        except httpx.HTTPError as e:
            _log.exception("longcat_stream_failed", error=repr(e))
            raise TransportError(f"LongCat stream failed: {e!r}") from e

    async def aclose(self) -> None:
        await self._client.aclose()
