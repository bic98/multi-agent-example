# 06. Review–Refine

콘텐츠 Agent가 초안을 만들고 QA Agent가 구조화된 승인 여부와 피드백을 반환합니다. 통과하거나 최대 3회에 도달하면 종료합니다.

```bash
python examples/06_review_refine/main.py
```

가능한 항목은 unit test·schema·checksum 같은 결정적 grader로 먼저 평가하고 LLM judge는 보조로 사용하십시오.
