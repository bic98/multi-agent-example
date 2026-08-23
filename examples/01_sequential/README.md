# 01. Sequential

`brief → spatial → content → QA`처럼 앞 단계 결과가 다음 단계 입력인 고정 파이프라인입니다. 순서는 LLM이 추측하지 않고 코드가 강제합니다.

```bash
python examples/01_sequential/main.py
```

실제 시스템에서는 각 단계의 structured output 검증 실패 시 다음 edge를 실행하지 마십시오.
