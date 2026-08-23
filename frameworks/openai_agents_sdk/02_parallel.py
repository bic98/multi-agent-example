import asyncio

from common import MODEL, TASK

from agents import Agent, Runner, trace

specialists = [
    Agent(
        name="spatial_specialist",
        model=MODEL,
        instructions="공간·동선 타당성만 분석하고 근거와 미확정 항목을 표시하라.",
    ),
    Agent(
        name="av_specialist",
        model=MODEL,
        instructions="AV·서버·센서 타당성만 분석하고 근거와 미확정 항목을 표시하라.",
    ),
    Agent(
        name="rights_specialist",
        model=MODEL,
        instructions="자산·권리 위험만 분석하고 확인이 필요한 항목을 표시하라.",
    ),
]
synthesizer = Agent(
    name="project_synthesizer",
    model=MODEL,
    instructions="독립 검토를 중복 제거하고 충돌·근거·미결 질문과 함께 종합하라.",
)


async def main() -> None:
    with trace(workflow_name="parallel_exhibition_review"):
        results = await asyncio.gather(
            *(Runner.run(agent, TASK, max_turns=4) for agent in specialists)
        )
        evidence = "\n\n".join(
            f"[{agent.name}]\n{result.final_output}"
            for agent, result in zip(specialists, results, strict=True)
        )
        final = await Runner.run(
            synthesizer,
            f"원 요청:\n{TASK}\n\n전문 검토:\n{evidence}",
            max_turns=4,
        )
    print(final.final_output)


if __name__ == "__main__":
    asyncio.run(main())
