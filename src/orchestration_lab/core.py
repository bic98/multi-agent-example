from __future__ import annotations

import asyncio
import copy
import inspect
import time
import uuid
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import asdict, dataclass, field
from typing import Any


class BudgetExceeded(RuntimeError):
    """Raised before an agent call would exceed the workflow budget."""


@dataclass(frozen=True)
class AgentSpec:
    """The contract exposed to an orchestrator before an agent is called."""

    name: str
    description: str
    inputs: tuple[str, ...] = ()
    outputs: tuple[str, ...] = ("content",)
    can_handoff_to: tuple[str, ...] = ()
    side_effects: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.name or not self.name.replace("_", "").isalnum():
            raise ValueError(
                "Agent names must contain only letters, numbers, and underscores"
            )


@dataclass(frozen=True)
class WorkItem:
    """A task plus explicitly selected state sent to one agent."""

    instruction: str
    data: Mapping[str, Any] = field(default_factory=dict)
    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex)

    def derive(
        self,
        *,
        instruction: str | None = None,
        data: Mapping[str, Any] | None = None,
    ) -> WorkItem:
        return WorkItem(
            instruction=instruction if instruction is not None else self.instruction,
            data=dict(data) if data is not None else dict(self.data),
            trace_id=self.trace_id,
        )


@dataclass(frozen=True)
class AgentOutput:
    """Structured output used by every orchestration pattern."""

    agent: str
    content: str
    data: Mapping[str, Any] = field(default_factory=dict)
    status: str = "ok"
    handoff_to: str | None = None
    approved: bool | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TraceEvent:
    sequence: int
    timestamp: float
    kind: str
    agent: str
    trace_id: str
    detail: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class EventLog:
    """One ordered trace shared by parent and isolated child contexts."""

    def __init__(self) -> None:
        self._events: list[TraceEvent] = []
        self._lock = asyncio.Lock()

    async def add(
        self,
        *,
        kind: str,
        agent: str,
        trace_id: str,
        detail: Mapping[str, Any] | None = None,
    ) -> None:
        async with self._lock:
            self._events.append(
                TraceEvent(
                    sequence=len(self._events) + 1,
                    timestamp=time.time(),
                    kind=kind,
                    agent=agent,
                    trace_id=trace_id,
                    detail=dict(detail or {}),
                )
            )

    @property
    def events(self) -> tuple[TraceEvent, ...]:
        return tuple(self._events)


class RunBudget:
    """A concurrency-safe cap shared across all branches of one workflow."""

    def __init__(self, max_agent_calls: int = 32) -> None:
        if max_agent_calls < 1:
            raise ValueError("max_agent_calls must be at least 1")
        self.max_agent_calls = max_agent_calls
        self.agent_calls = 0
        self._lock = asyncio.Lock()

    async def consume(self, agent_name: str) -> int:
        async with self._lock:
            if self.agent_calls >= self.max_agent_calls:
                raise BudgetExceeded(
                    f"Agent-call budget exhausted before calling {agent_name!r} "
                    f"({self.agent_calls}/{self.max_agent_calls})"
                )
            self.agent_calls += 1
            return self.agent_calls


@dataclass
class RunContext:
    """Runtime state. Parallel branches get state copies but share trace and budget."""

    state: dict[str, Any] = field(default_factory=dict)
    event_log: EventLog = field(default_factory=EventLog)
    budget: RunBudget = field(default_factory=RunBudget)

    def fork(self, *, isolate_state: bool = True) -> RunContext:
        state = copy.deepcopy(self.state) if isolate_state else self.state
        return RunContext(state=state, event_log=self.event_log, budget=self.budget)


AgentHandler = Callable[
    [WorkItem, RunContext], AgentOutput | str | Awaitable[AgentOutput | str]
]


class Agent:
    """A minimal executable agent: contract plus sync or async handler."""

    def __init__(self, spec: AgentSpec, handler: AgentHandler) -> None:
        self.spec = spec
        self._handler = handler

    async def run(self, item: WorkItem, context: RunContext) -> AgentOutput:
        call_number = await context.budget.consume(self.spec.name)
        await context.event_log.add(
            kind="agent_started",
            agent=self.spec.name,
            trace_id=item.trace_id,
            detail={"call_number": call_number},
        )
        started = time.perf_counter()
        try:
            result = self._handler(item, context)
            if inspect.isawaitable(result):
                result = await result
            output = (
                result
                if isinstance(result, AgentOutput)
                else AgentOutput(agent=self.spec.name, content=str(result))
            )
            if output.agent != self.spec.name:
                raise ValueError(
                    f"Handler for {self.spec.name!r} returned output for {output.agent!r}"
                )
        except Exception as exc:
            await context.event_log.add(
                kind="agent_failed",
                agent=self.spec.name,
                trace_id=item.trace_id,
                detail={"error_type": type(exc).__name__, "message": str(exc)},
            )
            raise

        await context.event_log.add(
            kind="agent_finished",
            agent=self.spec.name,
            trace_id=item.trace_id,
            detail={
                "elapsed_ms": round((time.perf_counter() - started) * 1000, 3),
                "handoff_to": output.handoff_to,
                "approved": output.approved,
            },
        )
        return output


@dataclass(frozen=True)
class WorkflowResult:
    pattern: str
    final: AgentOutput
    outputs: tuple[AgentOutput, ...]
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "pattern": self.pattern,
            "final": self.final.to_dict(),
            "outputs": [output.to_dict() for output in self.outputs],
            "metadata": dict(self.metadata),
        }
