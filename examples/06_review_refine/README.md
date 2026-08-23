# 06. Review–Refine — 생성·평가·수정 품질 루프

> Generator가 초안을 만들고 Reviewer가 명시적 기준으로 평가한 뒤, 통과하지 못한 항목만 수정하여 다시 검토하는 bounded loop입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 Generator·Reviewer·deterministic validator와 최대 반복을 지시합니다.

[최종 통합본의 Review–Refine 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#10-review-refine-loop)을 `media_content_agent`와 `integration_qa_agent`로 구현했습니다.

## 제어 흐름

```mermaid
flowchart LR
    request([요구사항]) --> creator[media_content_agent]
    creator --> reviewer[integration_qa_agent]
    reviewer --> passed{"approved = true?"}
    passed -->|예| output([승인된 draft])
    passed -->|아니오| limit{"max_rounds 도달?"}
    limit -->|아니오| feedback[구조화 feedback]
    feedback --> creator
    limit -->|예| stop([미승인 상태로 종료·사람 검토])
```

![Review–Refine 패턴](../../assets/agent-orchestration-handbook/patterns/review-refine.png)

## 역할 분리

### Generator

- 콘텐츠 초안과 revision 생성
- 이전 draft와 실패 항목을 반영
- 평가 기준을 임의로 바꾸지 않음

### Reviewer

- `approved: true | false`를 구조화해 반환
- score, 실패 항목, 수정 가능한 feedback 제공
- 안전·권리·성능 gate 실패 시 통과를 선언하지 않음

같은 Agent가 작성과 최종 판정을 동시에 하면 자기 오류를 반복할 가능성이 커집니다. 역할, Prompt, Tool, 가능하면 모델·검증 수단도 분리합니다.

## 결정적 검증 우선

가능한 항목은 LLM Reviewer보다 먼저 코드로 검사합니다.

```text
Schema parsing
→ 필수 필드
→ checksum·파일 존재
→ unit/integration test
→ lint·정적 분석
→ LLM rubric
→ 필요 시 인간 검토
```

LLM judge의 “좋다·나쁘다”보다 재현 가능한 실패 목록이 중요합니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`review_refine_demo`](../../src/orchestration_lab/demo_suite.py)
- loop 구현: [`review_refine`](../../src/orchestration_lab/patterns.py)
- QA 역할: [`integration_qa_agent`](../../agents/integration_qa_agent/AGENT.md)

핵심 종료 구조:

```python
for round_number in range(1, max_rounds + 1):
    review = await reviewer.run(draft)
    if review.approved is True:
        return approved_result
    draft = await creator.run(feedback=review)
return max_rounds_result
```

## 실행

```bash
python examples/06_review_refine/main.py
# 또는
orchestration-lab review_refine
```

교육용 Agent는 첫 draft를 보완 요청하고 revision 2를 승인합니다. 출력의 `metadata.approved`, `metadata.rounds`, Agent trace를 확인하십시오.

## 적합한 경우

- 규정 준수 문서·API 명세·코드·테스트
- 권리·안전·브랜드 문체처럼 명시적 rubric이 있는 산출물
- 한 번의 생성보다 반복 보완이 중요한 업무

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| 무한 수정 | `max_rounds`와 호출 예산 |
| 같은 피드백 반복 | non-improvement·stall 감지 |
| Reviewer 편향 | deterministic test·다른 모델·인간 calibration |
| 기준 이동 | 실행 전 rubric과 pass threshold 고정 |
| 실패 원인 유실 | revision별 feedback·trace·artifact version 저장 |

최대 반복에 도달하면 성공으로 가장하지 않고 현재 draft, 실패 보고서, 인간 검토 요청을 함께 반환해야 합니다.
