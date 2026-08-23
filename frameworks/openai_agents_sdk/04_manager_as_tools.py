import asyncio

from common import MODEL, TASK

from agents import Agent, Runner, trace

spatial_agent = Agent(
    name="spatial_specialist",
    model=MODEL,
    instructions="공간·관람 동선만 분석하라.",
)
av_agent = Agent(
    name="av_specialist",
    model=MODEL,
    instructions="AV·서버·센서 통합만 분석하라.",
)
manager = Agent(
    name="project_manager",
    model=MODEL,
    instructions=(
        "사용자와의 대화와 최종 답을 소유하라. 필요한 전문 도구만 호출하고 "
        "결과의 충돌과 미확정 항목을 직접 종합하라."
    ),
    tools=[
        spatial_agent.as_tool(
            tool_name="review_spatial_design",
            tool_description="공간과 관람 동선 타당성을 검토한다.",
        ),
        av_agent.as_tool(
            tool_name="review_av_system",
            tool_description="AV·서버·센서 통합 타당성을 검토한다.",
        ),
    ],
)


async def main() -> None:
    with trace(workflow_name="manager_as_tools"):
        result = await Runner.run(manager, TASK, max_turns=8)
    print(result.final_output)


if __name__ == "__main__":
    asyncio.run(main())
