import asyncio

from common import MODEL

from agents import Agent, Runner, trace

budget_agent = Agent(
    name="budget_procurement_agent",
    model=MODEL,
    handoff_description="예산·견적·구매 승인 준비 요청을 담당한다.",
    instructions="견적을 정규화하고 승인 전에는 구매나 발주를 실행하지 마라.",
)
rights_agent = Agent(
    name="rights_asset_protection_agent",
    model=MODEL,
    handoff_description="저작권·외부 자산·납품 권리 요청을 담당한다.",
    instructions="불명확한 권리를 clear로 추정하지 말고 인간 검토로 올려라.",
)
triage_agent = Agent(
    name="project_triage_agent",
    model=MODEL,
    instructions="예산 요청은 예산 Agent, 권리 요청은 권리 Agent에게 인계하라.",
    handoffs=[budget_agent, rights_agent],
)


async def main() -> None:
    with trace(workflow_name="project_handoff"):
        result = await Runner.run(
            triage_agent,
            "외부 음원 라이선스 범위와 승인 절차를 검토해 줘.",
            max_turns=6,
        )
    print(f"last_agent={result.last_agent.name}")
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
