from __future__ import annotations

import asyncio
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from .core import Agent, AgentOutput, RunContext, WorkflowResult, WorkItem


def _compact(outputs: Sequence[AgentOutput]) -> list[dict[str, Any]]:
    return [
        {
            "agent": output.agent,
            "content": output.content,
            "data": dict(output.data),
            "status": output.status,
        }
        for output in outputs
    ]


async def sequential(
    agents: Sequence[Agent], item: WorkItem, context: RunContext
) -> WorkflowResult:
    """Run a dependency chain and pass each structured result to the next step."""

    if not agents:
        raise ValueError("sequential requires at least one agent")
    outputs: list[AgentOutput] = []
    current = item
    for agent in agents:
        output = await agent.run(current, context)
        outputs.append(output)
        current = item.derive(
            data={
                "original": dict(item.data),
                "previous": output.to_dict(),
                "history": _compact(outputs),
            }
        )
    return WorkflowResult(
        pattern="sequential",
        final=outputs[-1],
        outputs=tuple(outputs),
        metadata={"order": [agent.spec.name for agent in agents]},
    )


async def parallel(
    agents: Sequence[Agent],
    item: WorkItem,
    context: RunContext,
    *,
    max_concurrency: int | None = None,
) -> WorkflowResult:
    """Fan out independent work into isolated state branches, preserving result order."""

    if not agents:
        raise ValueError("parallel requires at least one agent")
    if max_concurrency is not None and max_concurrency < 1:
        raise ValueError("max_concurrency must be at least 1")
    semaphore = asyncio.Semaphore(max_concurrency or len(agents))

    async def invoke(agent: Agent) -> AgentOutput:
        async with semaphore:
            branch_context = context.fork(isolate_state=True)
            branch_item = item.derive(
                data={**dict(item.data), "branch": agent.spec.name}
            )
            return await agent.run(branch_item, branch_context)

    outputs = list(await asyncio.gather(*(invoke(agent) for agent in agents)))
    final = AgentOutput(
        agent="parallel_collector",
        content="\n".join(f"[{o.agent}] {o.content}" for o in outputs),
        data={"results": _compact(outputs)},
    )
    return WorkflowResult(
        pattern="parallel",
        final=final,
        outputs=tuple(outputs),
        metadata={
            "branches": [agent.spec.name for agent in agents],
            "max_concurrency": max_concurrency or len(agents),
            "state_isolation": True,
        },
    )


async def fan_out_fan_in(
    workers: Sequence[Agent],
    aggregator: Agent,
    item: WorkItem,
    context: RunContext,
    *,
    max_concurrency: int | None = None,
) -> WorkflowResult:
    branches = await parallel(workers, item, context, max_concurrency=max_concurrency)
    aggregate_item = item.derive(
        data={**dict(item.data), "branch_results": _compact(branches.outputs)}
    )
    final = await aggregator.run(aggregate_item, context)
    return WorkflowResult(
        pattern="fan_out_fan_in",
        final=final,
        outputs=(*branches.outputs, final),
        metadata=dict(branches.metadata),
    )


HandoffPolicy = Callable[[WorkItem, AgentOutput, Sequence[str]], WorkItem]


def summary_handoff_policy(
    original: WorkItem, output: AgentOutput, path: Sequence[str]
) -> WorkItem:
    """Pass a bounded handoff packet, not an unfiltered conversation transcript."""

    return original.derive(
        data={
            "original": dict(original.data),
            "handoff": {
                "from": output.agent,
                "summary": output.content,
                "data": dict(output.data),
                "path": list(path),
            },
        }
    )


async def handoff(
    registry: Mapping[str, Agent],
    start: str,
    item: WorkItem,
    context: RunContext,
    *,
    max_handoffs: int = 4,
    context_policy: HandoffPolicy = summary_handoff_policy,
) -> WorkflowResult:
    """Transfer active ownership between agents with a bounded context policy."""

    if start not in registry:
        raise KeyError(f"Unknown start agent: {start}")
    if max_handoffs < 0:
        raise ValueError("max_handoffs cannot be negative")

    active = start
    current = item
    path: list[str] = []
    outputs: list[AgentOutput] = []
    for transition in range(max_handoffs + 1):
        agent = registry[active]
        path.append(active)
        output = await agent.run(current, context)
        outputs.append(output)
        if output.handoff_to is None:
            return WorkflowResult(
                pattern="handoff",
                final=output,
                outputs=tuple(outputs),
                metadata={"path": path, "handoffs": transition},
            )
        if transition == max_handoffs:
            raise RuntimeError(f"Handoff limit reached: {' -> '.join(path)}")
        if output.handoff_to not in registry:
            raise KeyError(f"Unknown handoff target: {output.handoff_to}")
        if (
            agent.spec.can_handoff_to
            and output.handoff_to not in agent.spec.can_handoff_to
        ):
            raise PermissionError(
                f"{active} is not allowed to hand off to {output.handoff_to}"
            )
        active = output.handoff_to
        current = context_policy(item, output, path)

    raise AssertionError("unreachable")


def _assignments(output: AgentOutput) -> list[dict[str, Any]]:
    raw = output.data.get("assignments")
    if not isinstance(raw, list) or not raw:
        raise ValueError("Supervisor output must contain a non-empty assignments list")
    assignments: list[dict[str, Any]] = []
    for entry in raw:
        if not isinstance(entry, Mapping) or not isinstance(entry.get("agent"), str):
            raise TypeError("Each assignment must contain an agent name")
        assignments.append(dict(entry))
    return assignments


async def supervisor_workers(
    supervisor: Agent,
    workers: Mapping[str, Agent],
    aggregator: Agent,
    item: WorkItem,
    context: RunContext,
    *,
    max_concurrency: int = 3,
) -> WorkflowResult:
    """Let a supervisor create bounded assignments, then fan out and synthesize."""

    plan_item = item.derive(data={**dict(item.data), "worker_names": list(workers)})
    plan = await supervisor.run(plan_item, context)
    assignments = _assignments(plan)
    selected: list[Agent] = []
    work_items: list[WorkItem] = []
    for assignment in assignments:
        name = assignment["agent"]
        if name not in workers:
            raise KeyError(f"Supervisor selected unknown worker: {name}")
        selected.append(workers[name])
        work_items.append(
            item.derive(
                instruction=str(assignment.get("instruction", item.instruction)),
                data={**dict(item.data), **dict(assignment.get("data", {}))},
            )
        )

    semaphore = asyncio.Semaphore(max_concurrency)

    async def invoke(agent: Agent, work: WorkItem) -> AgentOutput:
        async with semaphore:
            return await agent.run(work, context.fork(isolate_state=True))

    worker_outputs = list(
        await asyncio.gather(
            *(
                invoke(agent, work)
                for agent, work in zip(selected, work_items, strict=True)
            )
        )
    )
    final = await aggregator.run(
        item.derive(
            data={
                **dict(item.data),
                "supervisor_plan": plan.to_dict(),
                "worker_results": _compact(worker_outputs),
            }
        ),
        context,
    )
    return WorkflowResult(
        pattern="supervisor_workers",
        final=final,
        outputs=(plan, *worker_outputs, final),
        metadata={
            "selected_workers": [agent.spec.name for agent in selected],
            "max_concurrency": max_concurrency,
        },
    )


@dataclass(frozen=True)
class Team:
    name: str
    supervisor: Agent
    workers: Mapping[str, Agent]
    aggregator: Agent


async def hierarchical(
    teams: Sequence[Team],
    root_aggregator: Agent,
    item: WorkItem,
    context: RunContext,
    *,
    max_team_concurrency: int = 2,
    max_worker_concurrency: int = 3,
) -> WorkflowResult:
    """Run supervisor-led teams, then send team artifacts to a root aggregator."""

    if not teams:
        raise ValueError("hierarchical requires at least one team")
    semaphore = asyncio.Semaphore(max_team_concurrency)

    async def run_team(team: Team) -> WorkflowResult:
        async with semaphore:
            team_item = item.derive(data={**dict(item.data), "team": team.name})
            return await supervisor_workers(
                team.supervisor,
                team.workers,
                team.aggregator,
                team_item,
                context.fork(isolate_state=True),
                max_concurrency=max_worker_concurrency,
            )

    team_results = list(await asyncio.gather(*(run_team(team) for team in teams)))
    final = await root_aggregator.run(
        item.derive(
            data={
                **dict(item.data),
                "team_results": [
                    {"team": team.name, "result": result.final.to_dict()}
                    for team, result in zip(teams, team_results, strict=True)
                ],
            }
        ),
        context,
    )
    all_outputs = tuple(
        output for result in team_results for output in result.outputs
    ) + (final,)
    return WorkflowResult(
        pattern="hierarchical",
        final=final,
        outputs=all_outputs,
        metadata={"teams": [team.name for team in teams]},
    )


async def review_refine(
    creator: Agent,
    reviewer: Agent,
    item: WorkItem,
    context: RunContext,
    *,
    max_rounds: int = 3,
) -> WorkflowResult:
    """Bounded evaluator-optimizer loop with an explicit approval signal."""

    if max_rounds < 1:
        raise ValueError("max_rounds must be at least 1")
    outputs: list[AgentOutput] = []
    draft = await creator.run(item, context)
    outputs.append(draft)
    for round_number in range(1, max_rounds + 1):
        review = await reviewer.run(
            item.derive(
                data={
                    **dict(item.data),
                    "draft": draft.to_dict(),
                    "round": round_number,
                }
            ),
            context,
        )
        outputs.append(review)
        if review.approved is True:
            return WorkflowResult(
                pattern="review_refine",
                final=draft,
                outputs=tuple(outputs),
                metadata={"approved": True, "rounds": round_number},
            )
        if round_number == max_rounds:
            break
        draft = await creator.run(
            item.derive(
                data={
                    **dict(item.data),
                    "previous_draft": draft.to_dict(),
                    "feedback": review.to_dict(),
                    "revision": round_number + 1,
                }
            ),
            context,
        )
        outputs.append(draft)

    return WorkflowResult(
        pattern="review_refine",
        final=draft,
        outputs=tuple(outputs),
        metadata={"approved": False, "rounds": max_rounds, "stop": "max_rounds"},
    )


@dataclass
class Blackboard:
    values: dict[str, Any] = field(default_factory=dict)
    version: int = 0
    history: list[dict[str, Any]] = field(default_factory=list)

    def snapshot(self) -> dict[str, Any]:
        return {"version": self.version, "values": dict(self.values)}

    def merge(self, author: str, writes: Mapping[str, Any]) -> int:
        changes = 0
        for key, value in writes.items():
            if self.values.get(key) == value:
                continue
            before = self.values.get(key)
            self.values[key] = value
            self.version += 1
            changes += 1
            self.history.append(
                {
                    "version": self.version,
                    "author": author,
                    "key": key,
                    "before": before,
                    "after": value,
                }
            )
        return changes


async def blackboard(
    agents: Sequence[Agent],
    board: Blackboard,
    item: WorkItem,
    context: RunContext,
    *,
    max_rounds: int = 4,
) -> WorkflowResult:
    """Iterate over a versioned shared artifact using snapshot-isolated branches."""

    if max_rounds < 1:
        raise ValueError("max_rounds must be at least 1")
    outputs: list[AgentOutput] = []
    stop = "max_rounds"
    rounds = 0
    for round_number in range(1, max_rounds + 1):
        rounds = round_number
        round_item = item.derive(
            data={
                **dict(item.data),
                "round": round_number,
                "blackboard": board.snapshot(),
            }
        )
        result = await parallel(agents, round_item, context)
        outputs.extend(result.outputs)
        changes = 0
        for output in result.outputs:
            writes = output.data.get("writes", {})
            if not isinstance(writes, Mapping):
                raise TypeError(
                    f"{output.agent} returned non-mapping blackboard writes"
                )
            changes += board.merge(output.agent, writes)
        if changes == 0:
            stop = "converged"
            break

    final = AgentOutput(
        agent="blackboard",
        content=json.dumps(board.snapshot(), ensure_ascii=False, sort_keys=True),
        data={"blackboard": board.snapshot(), "history": list(board.history)},
    )
    return WorkflowResult(
        pattern="blackboard",
        final=final,
        outputs=(*outputs, final),
        metadata={"rounds": rounds, "stop": stop, "version": board.version},
    )


async def debate_jury(
    proposers: Sequence[Agent],
    critics: Sequence[Agent],
    judge: Agent,
    item: WorkItem,
    context: RunContext,
) -> WorkflowResult:
    """Separate independent proposals, cross-critique, and final adjudication."""

    proposals = await parallel(proposers, item, context)
    critique_item = item.derive(
        data={**dict(item.data), "proposals": _compact(proposals.outputs)}
    )
    critiques = await parallel(critics, critique_item, context)
    final = await judge.run(
        item.derive(
            data={
                **dict(item.data),
                "proposals": _compact(proposals.outputs),
                "critiques": _compact(critiques.outputs),
            }
        ),
        context,
    )
    return WorkflowResult(
        pattern="debate_jury",
        final=final,
        outputs=(*proposals.outputs, *critiques.outputs, final),
        metadata={
            "proposers": [agent.spec.name for agent in proposers],
            "critics": [agent.spec.name for agent in critics],
        },
    )


async def dynamic_plan(
    planner: Agent,
    registry: Mapping[str, Agent],
    item: WorkItem,
    context: RunContext,
    *,
    max_stages: int = 6,
    max_concurrency: int = 3,
) -> WorkflowResult:
    """Execute a validated plan shaped as sequential stages of parallel workers."""

    plan = await planner.run(
        item.derive(data={**dict(item.data), "available_agents": list(registry)}),
        context,
    )
    raw_stages = plan.data.get("stages")
    if not isinstance(raw_stages, list) or not raw_stages:
        raise ValueError("Planner output must contain a non-empty stages list")
    if len(raw_stages) > max_stages:
        raise ValueError(f"Plan has {len(raw_stages)} stages; maximum is {max_stages}")

    outputs: list[AgentOutput] = [plan]
    accumulated: list[AgentOutput] = []
    stage_names: list[list[str]] = []
    for index, raw_stage in enumerate(raw_stages, start=1):
        if not isinstance(raw_stage, list) or not raw_stage:
            raise ValueError(f"Stage {index} must be a non-empty list")
        names = [str(name) for name in raw_stage]
        unknown = [name for name in names if name not in registry]
        if unknown:
            raise KeyError(f"Unknown agents in stage {index}: {unknown}")
        stage_names.append(names)
        stage_item = item.derive(
            data={
                **dict(item.data),
                "stage": index,
                "prior_results": _compact(accumulated),
            }
        )
        stage = await parallel(
            [registry[name] for name in names],
            stage_item,
            context,
            max_concurrency=max_concurrency,
        )
        outputs.extend(stage.outputs)
        accumulated.extend(stage.outputs)

    last_stage = outputs[-len(stage_names[-1]) :]
    final = (
        last_stage[0]
        if len(last_stage) == 1
        else AgentOutput(
            agent="dynamic_plan_collector",
            content="\n".join(f"[{o.agent}] {o.content}" for o in last_stage),
            data={"results": _compact(last_stage)},
        )
    )
    return WorkflowResult(
        pattern="dynamic_plan",
        final=final,
        outputs=tuple(outputs),
        metadata={"stages": stage_names, "max_stages": max_stages},
    )


SpeakerSelector = Callable[[Sequence[AgentOutput], Sequence[Agent]], str]
StopPredicate = Callable[[Sequence[AgentOutput]], bool]


async def group_chat(
    participants: Sequence[Agent],
    selector: SpeakerSelector,
    item: WorkItem,
    context: RunContext,
    *,
    stop_when: StopPredicate,
    max_rounds: int = 8,
) -> WorkflowResult:
    """Share a bounded transcript while selecting exactly one speaker per round."""

    if not participants:
        raise ValueError("group_chat requires at least one participant")
    if max_rounds < 1:
        raise ValueError("max_rounds must be at least 1")
    registry = {agent.spec.name: agent for agent in participants}
    if len(registry) != len(participants):
        raise ValueError("group_chat participant names must be unique")

    transcript: list[AgentOutput] = []
    stop = "max_rounds"
    for round_number in range(1, max_rounds + 1):
        speaker_name = selector(tuple(transcript), participants)
        if speaker_name not in registry:
            raise KeyError(f"Selector returned unknown speaker: {speaker_name}")
        output = await registry[speaker_name].run(
            item.derive(
                data={
                    **dict(item.data),
                    "round": round_number,
                    "shared_transcript": _compact(transcript),
                }
            ),
            context,
        )
        transcript.append(output)
        if stop_when(tuple(transcript)):
            stop = "predicate"
            break

    return WorkflowResult(
        pattern="group_chat",
        final=transcript[-1],
        outputs=tuple(transcript),
        metadata={
            "rounds": len(transcript),
            "stop": stop,
            "speakers": [output.agent for output in transcript],
        },
    )


async def magentic_ledger(
    manager: Agent,
    registry: Mapping[str, Agent],
    plan: Sequence[str],
    item: WorkItem,
    context: RunContext,
    *,
    max_rounds: int = 8,
    max_stalls: int = 2,
    max_replans: int = 1,
) -> WorkflowResult:
    """Manager/worker loop with task ledger, progress ledger, and bounded replanning."""

    if not plan:
        raise ValueError("magentic_ledger requires a non-empty plan")
    unknown = [name for name in plan if name not in registry]
    if unknown:
        raise KeyError(f"Unknown agents in plan: {unknown}")
    if min(max_rounds, max_stalls) < 1 or max_replans < 0:
        raise ValueError("Invalid round, stall, or replan limit")

    ledger: dict[str, Any] = {
        "plan": list(plan),
        "completed": [],
        "progress": [],
        "stalls": 0,
        "replans": 0,
    }
    outputs: list[AgentOutput] = []
    previous_fingerprint: tuple[str, str] | None = None

    for round_number in range(1, max_rounds + 1):
        decision = await manager.run(
            item.derive(data={**dict(item.data), "ledger": dict(ledger)}),
            context,
        )
        outputs.append(decision)
        if decision.data.get("finish") is True:
            return WorkflowResult(
                pattern="magentic_ledger",
                final=decision,
                outputs=tuple(outputs),
                metadata={**ledger, "rounds": round_number - 1, "stop": "complete"},
            )

        next_agent = decision.data.get("next_agent")
        if not isinstance(next_agent, str) or next_agent not in registry:
            raise ValueError("Manager must return a valid next_agent or finish=true")
        worker = await registry[next_agent].run(
            item.derive(
                instruction=str(decision.data.get("instruction", item.instruction)),
                data={**dict(item.data), "ledger": dict(ledger)},
            ),
            context,
        )
        outputs.append(worker)
        fingerprint = (worker.agent, worker.content)
        if fingerprint == previous_fingerprint:
            ledger["stalls"] += 1
        else:
            ledger["stalls"] = 0
        previous_fingerprint = fingerprint
        ledger["progress"].append(worker.to_dict())
        if worker.status == "ok" and next_agent not in ledger["completed"]:
            ledger["completed"].append(next_agent)

        if ledger["stalls"] >= max_stalls:
            if ledger["replans"] >= max_replans:
                return WorkflowResult(
                    pattern="magentic_ledger",
                    final=worker,
                    outputs=tuple(outputs),
                    metadata={**ledger, "rounds": round_number, "stop": "stall_limit"},
                )
            ledger["replans"] += 1
            ledger["stalls"] = 0

    return WorkflowResult(
        pattern="magentic_ledger",
        final=outputs[-1],
        outputs=tuple(outputs),
        metadata={**ledger, "rounds": max_rounds, "stop": "max_rounds"},
    )
