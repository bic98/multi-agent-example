import asyncio

from common import MODEL, TASK

from agents import Agent, Runner, trace

brief_agent = Agent(
    name="brief_proposal_agent",
    model=MODEL,
    instructions="요청을 검증 가능한 요구, 가정, 질문으로 구조화하라.",
)
spatial_agent = Agent(
    name="experience_spatial_agent",
    model=MODEL,
    instructions="요구를 visitor journey와 공간 제약으로 변환하라.",
)
qa_agent = Agent(
    name="integration_qa_agent",
    model=MODEL,
    instructions="요구와 공간안의 누락·충돌을 검토하고 go/no-go를 제안하라.",
)


async def main() -> None:
    with trace(workflow_name="sequential_exhibition_design"):
        brief = await Runner.run(brief_agent, TASK, max_turns=4)
        spatial = await Runner.run(
            spatial_agent,
            f"원 요청:\n{TASK}\n\n검증된 brief:\n{brief.final_output}",
            max_turns=4,
        )
        review = await Runner.run(
            qa_agent,
            f"brief:\n{brief.final_output}\n\n공간안:\n{spatial.final_output}",
            max_turns=4,
        )
    print(review.final_output)


if __name__ == "__main__":
    asyncio.run(main())
