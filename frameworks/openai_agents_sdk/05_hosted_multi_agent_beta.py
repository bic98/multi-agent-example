"""Experimental Responses API example; schemas may change while the feature is beta."""

import os

from openai import OpenAI


def main() -> None:
    client = OpenAI()
    response = client.beta.responses.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-5.6-luna"),
        input=(
            "다음 전시안을 세 독립 관점(공간, AV, 권리)으로 병렬 검토하고, "
            "중복과 충돌을 조정한 우선순위 보고서를 작성하라: "
            "가족 관람객을 위한 20분 몰입형 미디어아트 전시"
        ),
        multi_agent={"enabled": True, "max_concurrent_subagents": 3},
        betas=["responses_multi_agent=v1"],
    )
    final_text = "".join(
        part.text
        for item in response.output
        if (
            item.type == "message"
            and item.agent is not None
            and item.agent.agent_name == "/root"
            and item.phase == "final_answer"
        )
        for part in item.content
        if part.type == "output_text"
    )
    print(final_text)


if __name__ == "__main__":
    main()
