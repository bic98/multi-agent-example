from __future__ import annotations

from .core import RunBudget, RunContext, WorkflowResult, WorkItem
from .demo_agents import build_demo_agent, build_roster
from .patterns import (
    Blackboard,
    Team,
    blackboard,
    debate_jury,
    dynamic_plan,
    fan_out_fan_in,
    group_chat,
    handoff,
    hierarchical,
    magentic_ledger,
    parallel,
    review_refine,
    sequential,
    supervisor_workers,
)

DEFAULT_TASK = "가족 관람객을 위한 20분 몰입형 미디어아트 전시를 설계하라."


def _context(max_calls: int = 40) -> RunContext:
    return RunContext(budget=RunBudget(max_agent_calls=max_calls))


async def single_agent_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    agent = build_demo_agent("brief_proposal_agent")
    output = await agent.run(WorkItem(task), context)
    return (
        WorkflowResult(
            pattern="single_agent_baseline",
            final=output,
            outputs=(output,),
            metadata={"purpose": "compare before adding coordination overhead"},
        ),
        context,
    )


async def sequential_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    roster = build_roster()
    result = await sequential(
        [
            roster["brief_proposal_agent"],
            roster["experience_spatial_agent"],
            roster["media_content_agent"],
            roster["integration_qa_agent"],
        ],
        WorkItem(task),
        context,
    )
    return result, context


async def parallel_demo(task: str = DEFAULT_TASK) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    roster = build_roster(delay=0.05)
    result = await fan_out_fan_in(
        [
            roster["experience_spatial_agent"],
            roster["media_content_agent"],
            roster["interactive_ai_agent"],
            roster["av_system_integration_agent"],
        ],
        roster["project_orchestrator_agent"],
        WorkItem(task),
        context,
        max_concurrency=3,
    )
    return result, context


async def handoff_demo(
    task: str = "센서 기반 인터랙션의 장애 fallback을 설계하라.",
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    roster = build_roster()
    result = await handoff(
        roster,
        "project_orchestrator_agent",
        WorkItem(task, data={"routing": True}),
        context,
        max_handoffs=2,
    )
    return result, context


async def supervisor_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    roster = build_roster()
    workers = {
        name: roster[name]
        for name in (
            "experience_spatial_agent",
            "media_content_agent",
            "budget_procurement_agent",
            "rights_asset_protection_agent",
        )
    }
    result = await supervisor_workers(
        roster["project_orchestrator_agent"],
        workers,
        build_demo_agent("project_orchestrator_agent", name="final_synthesis_agent"),
        WorkItem(task),
        context,
        max_concurrency=3,
    )
    return result, context


async def hierarchical_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context(max_calls=60)
    roster = build_roster()
    creative_team = Team(
        name="creative_team",
        supervisor=build_demo_agent("project_orchestrator_agent", name="creative_lead"),
        workers={
            "experience_spatial_agent": roster["experience_spatial_agent"],
            "media_content_agent": roster["media_content_agent"],
            "interactive_ai_agent": roster["interactive_ai_agent"],
        },
        aggregator=build_demo_agent(
            "brief_proposal_agent", name="creative_synthesizer"
        ),
    )
    delivery_team = Team(
        name="delivery_team",
        supervisor=build_demo_agent("project_orchestrator_agent", name="delivery_lead"),
        workers={
            "av_system_integration_agent": roster["av_system_integration_agent"],
            "budget_procurement_agent": roster["budget_procurement_agent"],
            "rights_asset_protection_agent": roster["rights_asset_protection_agent"],
            "installation_operations_agent": roster["installation_operations_agent"],
        },
        aggregator=build_demo_agent(
            "integration_qa_agent", name="delivery_synthesizer"
        ),
    )
    result = await hierarchical(
        [creative_team, delivery_team],
        roster["project_orchestrator_agent"],
        WorkItem(task),
        context,
    )
    return result, context


async def review_refine_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    result = await review_refine(
        build_demo_agent("media_content_agent"),
        build_demo_agent("integration_qa_agent"),
        WorkItem(task),
        context,
        max_rounds=3,
    )
    return result, context


async def blackboard_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    roster = build_roster()
    board = Blackboard(values={"goal": task})
    result = await blackboard(
        [
            roster["experience_spatial_agent"],
            roster["media_content_agent"],
            roster["av_system_integration_agent"],
            roster["rights_asset_protection_agent"],
        ],
        board,
        WorkItem(task),
        context,
        max_rounds=3,
    )
    return result, context


async def debate_jury_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    proposers = [
        build_demo_agent(
            "media_content_agent",
            name="content_proposer_safe",
            viewpoint="risk_first",
        ),
        build_demo_agent(
            "media_content_agent",
            name="content_proposer_bold",
            viewpoint="experience_first",
        ),
        build_demo_agent(
            "media_content_agent",
            name="content_proposer_budget",
            viewpoint="cost_first",
        ),
    ]
    critics = [
        build_demo_agent("rights_asset_protection_agent", name="rights_critic"),
        build_demo_agent("budget_procurement_agent", name="budget_critic"),
    ]
    result = await debate_jury(
        proposers,
        critics,
        build_demo_agent("integration_qa_agent", name="jury_agent"),
        WorkItem(task),
        context,
    )
    return result, context


async def dynamic_plan_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    roster = build_roster()
    registry = {
        name: agent
        for name, agent in roster.items()
        if name != "project_orchestrator_agent"
    }
    result = await dynamic_plan(
        roster["project_orchestrator_agent"],
        registry,
        WorkItem(task),
        context,
        max_stages=4,
        max_concurrency=3,
    )
    return result, context


async def group_chat_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    participants = [
        build_demo_agent("experience_spatial_agent"),
        build_demo_agent("media_content_agent"),
        build_demo_agent("av_system_integration_agent"),
        build_demo_agent("integration_qa_agent"),
    ]

    def round_robin(transcript, agents):
        return agents[len(transcript) % len(agents)].spec.name

    def one_turn_each(transcript):
        return len(transcript) >= len(participants)

    result = await group_chat(
        participants,
        round_robin,
        WorkItem(task),
        context,
        stop_when=one_turn_each,
        max_rounds=6,
    )
    return result, context


async def magentic_demo(task: str = DEFAULT_TASK) -> tuple[WorkflowResult, RunContext]:
    context = _context()
    roster = build_roster()
    plan = [
        "experience_spatial_agent",
        "interactive_ai_agent",
        "av_system_integration_agent",
        "integration_qa_agent",
    ]
    result = await magentic_ledger(
        roster["project_orchestrator_agent"],
        {name: roster[name] for name in plan},
        plan,
        WorkItem(task),
        context,
        max_rounds=6,
        max_stalls=2,
        max_replans=1,
    )
    return result, context


async def hybrid_stage_gate_demo(
    task: str = DEFAULT_TASK,
) -> tuple[WorkflowResult, RunContext]:
    context = _context(max_calls=60)
    roster = build_roster()
    item = WorkItem(task)

    feasibility = await parallel(
        [
            roster["experience_spatial_agent"],
            roster["av_system_integration_agent"],
            roster["rights_asset_protection_agent"],
        ],
        item,
        context,
        max_concurrency=3,
    )
    proposal = await sequential(
        [roster["brief_proposal_agent"], roster["budget_procurement_agent"]],
        item.derive(
            data={"branch_results": [o.to_dict() for o in feasibility.outputs]}
        ),
        context,
    )
    quality = await review_refine(
        roster["media_content_agent"],
        roster["integration_qa_agent"],
        item.derive(data={"proposal": proposal.final.to_dict()}),
        context,
        max_rounds=3,
    )
    final = await roster["project_orchestrator_agent"].run(
        item.derive(
            data={
                "worker_results": [
                    feasibility.final.to_dict(),
                    proposal.final.to_dict(),
                    quality.final.to_dict(),
                ]
            }
        ),
        context,
    )
    outputs = (
        *feasibility.outputs,
        *proposal.outputs,
        *quality.outputs,
        final,
    )
    return (
        WorkflowResult(
            pattern="hybrid_stage_gate",
            final=final,
            outputs=outputs,
            metadata={
                "stages": [
                    "parallel_feasibility",
                    "sequential_proposal",
                    "review_gate",
                    "human_ready",
                ],
                "quality_approved": quality.metadata["approved"],
            },
        ),
        context,
    )


DEMOS = {
    "single": single_agent_demo,
    "sequential": sequential_demo,
    "parallel": parallel_demo,
    "handoff": handoff_demo,
    "supervisor": supervisor_demo,
    "hierarchical": hierarchical_demo,
    "review_refine": review_refine_demo,
    "blackboard": blackboard_demo,
    "debate_jury": debate_jury_demo,
    "dynamic_plan": dynamic_plan_demo,
    "group_chat": group_chat_demo,
    "magentic": magentic_demo,
    "hybrid": hybrid_stage_gate_demo,
}


async def run_named(
    name: str, task: str | None = None
) -> tuple[WorkflowResult, RunContext]:
    if name not in DEMOS:
        raise KeyError(f"Unknown demo {name!r}; choose one of {', '.join(DEMOS)}")
    return await DEMOS[name](task or DEFAULT_TASK)
