from __future__ import annotations

import asyncio
import re
from collections.abc import Mapping
from typing import Any

from .core import Agent, AgentOutput, AgentSpec, RunContext, WorkItem

ROLE_CATALOG: dict[str, dict[str, Any]] = {
    "project_orchestrator_agent": {
        "description": "복수 전문영역의 작업 분해·배정·최종 종합",
        "deliverable": "project_status",
    },
    "brief_proposal_agent": {
        "description": "문의와 RFP를 검증 가능한 요구와 제안 구조로 변환",
        "deliverable": "requirement_matrix",
    },
    "experience_spatial_agent": {
        "description": "관람객 동선·장면·공간·조명을 하나의 경험으로 설계",
        "deliverable": "visitor_journey",
    },
    "media_content_agent": {
        "description": "프로젝션·LED·몰입형 영상 제작 패키지 설계",
        "deliverable": "storyboard",
    },
    "interactive_ai_agent": {
        "description": "센서·터치·모션 트래킹·AI 반응 로직 설계",
        "deliverable": "state_machine",
    },
    "av_system_integration_agent": {
        "description": "프로젝터·LED·음향·센서·서버·네트워크 통합",
        "deliverable": "signal_flow",
    },
    "budget_procurement_agent": {
        "description": "견적·수량·변경 요청을 예산 시나리오로 비교",
        "deliverable": "normalized_cost_sheet",
    },
    "rights_asset_protection_agent": {
        "description": "자산 권리와 납품·렌탈·배포 이력 관리",
        "deliverable": "rights_matrix",
    },
    "integration_qa_agent": {
        "description": "콘텐츠·소프트웨어·장비·공간·권리를 인수기준으로 검증",
        "deliverable": "test_matrix",
    },
    "installation_operations_agent": {
        "description": "설치·시운전·운영 인계·장애 대응",
        "deliverable": "operator_runbook",
    },
}

SPECIALISTS = tuple(
    name for name in ROLE_CATALOG if name != "project_orchestrator_agent"
)


def _keywords(text: str) -> list[str]:
    words = re.findall(r"[0-9A-Za-z가-힣_]+", text.lower())
    return list(dict.fromkeys(word for word in words if len(word) > 1))[:8]


def _compact_results(raw: Any) -> list[Mapping[str, Any]]:
    if not isinstance(raw, list):
        return []
    return [entry for entry in raw if isinstance(entry, Mapping)]


def _route(instruction: str) -> str:
    lowered = instruction.lower()
    rules = (
        (("예산", "견적", "비용", "구매"), "budget_procurement_agent"),
        (("권리", "저작권", "음원", "폰트"), "rights_asset_protection_agent"),
        (("센서", "인터랙션", "ai", "모션"), "interactive_ai_agent"),
        (("서버", "프로젝터", "led", "신호"), "av_system_integration_agent"),
        (("검수", "테스트", "qa", "품질"), "integration_qa_agent"),
        (("설치", "운영", "장애", "현장"), "installation_operations_agent"),
        (("공간", "동선", "관람객", "조명"), "experience_spatial_agent"),
        (("영상", "콘텐츠", "스토리보드"), "media_content_agent"),
    )
    for keywords, target in rules:
        if any(keyword in lowered for keyword in keywords):
            return target
    return "brief_proposal_agent"


def _planner_stages(available: list[str]) -> list[list[str]]:
    independent_priority = [
        "experience_spatial_agent",
        "media_content_agent",
        "interactive_ai_agent",
        "av_system_integration_agent",
        "budget_procurement_agent",
        "rights_asset_protection_agent",
    ]
    first = [name for name in independent_priority if name in available][:3]
    stages: list[list[str]] = []
    if first:
        stages.append(first)
    if "brief_proposal_agent" in available:
        stages.append(["brief_proposal_agent"])
    if "integration_qa_agent" in available:
        stages.append(["integration_qa_agent"])
    if not stages and available:
        stages.append(available[:1])
    return stages


def build_demo_agent(
    role: str,
    *,
    name: str | None = None,
    delay: float = 0.01,
    viewpoint: str = "balanced",
) -> Agent:
    """Build a deterministic teaching agent; no API key or network is used."""

    if role not in ROLE_CATALOG:
        raise KeyError(f"Unknown demo role: {role}")
    config = ROLE_CATALOG[role]
    agent_name = name or role
    handoffs = SPECIALISTS if role == "project_orchestrator_agent" else ()

    async def handler(item: WorkItem, context: RunContext) -> AgentOutput:
        if delay:
            await asyncio.sleep(delay)

        data = dict(item.data)

        if role == "project_orchestrator_agent":
            ledger = data.get("ledger")
            if isinstance(ledger, Mapping):
                plan = [str(value) for value in ledger.get("plan", [])]
                completed = {str(value) for value in ledger.get("completed", [])}
                remaining = [name for name in plan if name not in completed]
                if not remaining:
                    return AgentOutput(
                        agent=agent_name,
                        content="Task Ledger의 모든 작업이 완료되어 최종 종합합니다.",
                        data={"finish": True, "completed": list(completed)},
                    )
                return AgentOutput(
                    agent=agent_name,
                    content=f"다음 담당으로 {remaining[0]}을 선택했습니다.",
                    data={
                        "finish": False,
                        "next_agent": remaining[0],
                        "instruction": item.instruction,
                    },
                )

            if data.get("routing"):
                target = _route(item.instruction)
                return AgentOutput(
                    agent=agent_name,
                    content=f"요청을 {target} 담당으로 분류했습니다.",
                    data={"route_reason": "keyword_rule", "confidence": 0.8},
                    handoff_to=target,
                )

            if isinstance(data.get("available_agents"), list):
                available = [str(value) for value in data["available_agents"]]
                stages = _planner_stages(available)
                return AgentOutput(
                    agent=agent_name,
                    content=f"{len(stages)}단계 실행 계획을 만들었습니다.",
                    data={"stages": stages},
                )

            worker_results = _compact_results(
                data.get("worker_results") or data.get("branch_results")
            )
            team_results = _compact_results(data.get("team_results"))
            if worker_results or team_results:
                count = len(worker_results) + len(team_results)
                return AgentOutput(
                    agent=agent_name,
                    content=f"{count}개 전문 결과를 근거·위험·미결 항목 기준으로 통합했습니다.",
                    data={
                        "deliverables": ["project_status", "decision_log"],
                        "source_result_count": count,
                        "status": "ready",
                    },
                )

            worker_names = [str(value) for value in data.get("worker_names", [])]
            assignments = [
                {
                    "agent": worker_name,
                    "instruction": item.instruction,
                    "data": {"objective": f"{worker_name} 관점 독립 검토"},
                }
                for worker_name in worker_names[:6]
            ]
            return AgentOutput(
                agent=agent_name,
                content=f"{len(assignments)}개 독립 작업을 배정했습니다.",
                data={"assignments": assignments},
            )

        if role == "integration_qa_agent":
            proposals = _compact_results(data.get("proposals"))
            if proposals:
                chosen = max(
                    proposals,
                    key=lambda proposal: (
                        len(str(proposal.get("content", ""))),
                        str(proposal.get("agent", "")),
                    ),
                )
                return AgentOutput(
                    agent=agent_name,
                    content=f"검증 기준상 {chosen.get('agent')} 제안을 선택했습니다.",
                    data={"chosen_agent": chosen.get("agent"), "score": 0.9},
                    approved=True,
                )

            draft = data.get("draft")
            if isinstance(draft, Mapping):
                draft_data = draft.get("data", {})
                revision = (
                    int(draft_data.get("revision", 1))
                    if isinstance(draft_data, Mapping)
                    else 1
                )
                approved = revision >= 2
                return AgentOutput(
                    agent=agent_name,
                    content=(
                        "필수 근거와 fallback이 확인되어 승인합니다."
                        if approved
                        else "근거 ref와 장애 fallback을 보완해야 합니다."
                    ),
                    data={"score": 0.92 if approved else 0.62, "revision": revision},
                    approved=approved,
                )

        blackboard = data.get("blackboard")
        if isinstance(blackboard, Mapping):
            values = blackboard.get("values", {})
            key = f"artifact.{role}"
            value = f"{config['deliverable']}@v1"
            writes = (
                {}
                if isinstance(values, Mapping) and values.get(key) == value
                else {key: value}
            )
            return AgentOutput(
                agent=agent_name,
                content=f"공유 작업판에서 {key}를 검토했습니다.",
                data={"writes": writes},
            )

        proposals = _compact_results(data.get("proposals"))
        if proposals:
            return AgentOutput(
                agent=agent_name,
                content=f"{len(proposals)}개 제안의 가정·누락·검증 가능성을 비평했습니다.",
                data={"critic_viewpoint": viewpoint, "issues": ["evidence_gap"]},
            )

        combined = _compact_results(
            data.get("worker_results")
            or data.get("branch_results")
            or data.get("prior_results")
        )
        revision = int(data.get("revision", 1))
        if data.get("feedback"):
            revision = max(revision, 2)
        evidence = [
            f"local://demo/{role}/{keyword}"
            for keyword in _keywords(item.instruction)[:2]
        ]
        content = (
            f"{config['deliverable']} v{revision}: {item.instruction} — "
            f"{viewpoint} 관점, 입력 결과 {len(combined)}개 반영"
        )
        return AgentOutput(
            agent=agent_name,
            content=content,
            data={
                "role": role,
                "revision": revision,
                "deliverables": [config["deliverable"]],
                "verified_facts": [],
                "assumptions": ["오프라인 교육용 결정적 응답"],
                "evidence_refs": evidence,
                "status": "ready",
            },
        )

    return Agent(
        AgentSpec(
            name=agent_name,
            description=config["description"],
            inputs=("project_context", "instruction"),
            outputs=(config["deliverable"], "agent_result"),
            can_handoff_to=tuple(handoffs),
        ),
        handler,
    )


def build_roster(*, delay: float = 0.01) -> dict[str, Agent]:
    return {name: build_demo_agent(name, delay=delay) for name in ROLE_CATALOG}
