"""Parallel dispatcher. Fans out multiple `AgentRequest`s concurrently, fans in responses.

Design:
- `anyio.create_task_group` for structured concurrency. No raw asyncio primitives.
- Per-call budget is enforced by the Transport; the dispatcher adds a group-level cap.
- Results are returned in the order the planner emitted them (NOT completion order), so
  downstream composition is deterministic.
- Failed/timeout agents don't poison the batch — their `AgentResponse` carries the failure.

Hot-path perf notes:
- No intermediate list allocations beyond the result buffer.
- We preallocate the result list; coroutines write by index.
"""

from __future__ import annotations

from collections.abc import Sequence

import anyio
import structlog

from packages.contracts.agent_protocol import AgentRequest, AgentResponse, ResponseStatus
from packages.contracts.common import now_ms
from packages.core import Transport
from packages.core.budget import Budget

_log = structlog.get_logger(__name__)


class ParallelDispatcher:
    __slots__ = ("_transport",)

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    async def dispatch(
        self,
        requests: Sequence[AgentRequest],
        *,
        budget: Budget,
    ) -> list[AgentResponse]:
        """Fan out `requests` concurrently; return responses in input order.

        Callers receive a fully-populated list; failed entries have status != OK.
        """
        n = len(requests)
        if n == 0:
            return []

        results: list[AgentResponse | None] = [None] * n

        async def _call(i: int, req: AgentRequest) -> None:
            try:
                # Trim per-call deadline to the remaining group budget.
                req_budget = min(req.budget.wall_ms, budget.remaining_ms())
                if req_budget <= 0:
                    results[i] = _timeout_response(req, reason="group_budget_exceeded")
                    return
                # If the per-request budget had to be trimmed, pass a new budget; otherwise reuse.
                if req_budget < req.budget.wall_ms:
                    req = req.model_copy(
                        update={"budget": req.budget.model_copy(update={"wall_ms": req_budget})}
                    )
                results[i] = await self._transport.call_agent(req)
            except Exception as e:  # noqa: BLE001
                # Infrastructure failure. Return a FAILED response so caller can compose.
                _log.exception(
                    "dispatch_agent_failed",
                    agent=req.target_agent,
                    request_id=req.request_id,
                )
                results[i] = _failed_response(req, error=repr(e))

        async with anyio.create_task_group() as tg:
            for i, req in enumerate(requests):
                tg.start_soon(_call, i, req)

        # All slots must be filled by now.
        return [r for r in results if r is not None]


def _timeout_response(req: AgentRequest, *, reason: str) -> AgentResponse:
    return AgentResponse(
        request_id=req.request_id,
        trace_id=req.trace_id,
        status=ResponseStatus.TIMEOUT,
        result={"summary": ""},
        error_message=reason,
        completed_at=now_ms(),
    )


def _failed_response(req: AgentRequest, *, error: str) -> AgentResponse:
    return AgentResponse(
        request_id=req.request_id,
        trace_id=req.trace_id,
        status=ResponseStatus.FAILED,
        result={"summary": ""},
        error_message=error,
        completed_at=now_ms(),
    )
