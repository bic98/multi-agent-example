# 09. Dynamic Plan — 검증된 동적 Stage와 선택적 Agent 활성화

> Planner가 현재 목표와 사용 가능한 Agent를 보고 `순차 stage 안의 병렬 worker` 계획을 만들고, Runtime이 계획을 검증한 뒤 실행하는 구조입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 Agent registry, Planner JSON, Runtime allowlist와 상한을 지시합니다.

[최종 통합본의 Sparse·Dynamic Routing 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#133-sparse-또는-dynamic-mixture-of-agents)을 프레임워크 중립적인 동적 graph로 구현했습니다.

## 제어 흐름

```mermaid
flowchart LR
    request([요청]) --> planner[project_orchestrator_agent]
    planner --> plan[[Stage 계획]]
    plan --> validate{Agent·stage·budget 검증}
    validate --> stage1[Stage 1: 독립 Agent 병렬]
    stage1 --> stage2[Stage 2: 제안 종합]
    stage2 --> stage3[Stage 3: QA]
    stage3 --> result([최종 결과])
```

예제 Planner 출력:

```json
{
  "stages": [
    [
      "experience_spatial_agent",
      "media_content_agent",
      "interactive_ai_agent"
    ],
    ["brief_proposal_agent"],
    ["integration_qa_agent"]
  ]
}
```

바깥 배열은 순차 stage이고, 각 안쪽 배열은 동시에 실행 가능한 Agent 집합입니다.

![Sparse Dynamic Routing](../../assets/agent-orchestration-handbook/patterns/sparse-dynamic-moa.png)

## LLM Planner와 Runtime의 책임 분리

| Planner가 제안 | Runtime이 강제 |
|---|---|
| 필요한 Agent와 순서 | 등록된 Agent allowlist |
| 병렬 stage 구성 | `max_stages`, `max_concurrency` |
| 현재 task 설명 | 공유 호출 예산 |
| 다음 단계 판단 | unknown·empty stage 거부 |
| 의미 기반 재구성 | trace·timeout·취소·승인 |

규정과 안전처럼 예측 가능성이 중요한 부분은 LLM 판단에 맡기지 않고 코드로 고정합니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`dynamic_plan_demo`](../../src/orchestration_lab/demo_suite.py)
- Planner stage 실행: [`dynamic_plan`](../../src/orchestration_lab/patterns.py)
- Planner 역할: [`project_orchestrator_agent`](../../agents/project_orchestrator_agent/AGENT.md)

핵심 검증:

```python
if len(stages) > max_stages:
    raise ValueError("too many stages")
if any(name not in registry for name in stage):
    raise KeyError("unknown agent")
```

## 실행

```bash
python examples/09_dynamic_plan/main.py
# 또는
orchestration-lab dynamic_plan
```

## 적합한 경우

- 요청마다 필요한 전문성이 달라질 때
- Agent pool이 크지만 매번 일부만 사용해야 할 때
- 고정 graph와 의미 기반 선택을 혼합할 때
- 순차와 병렬을 하나의 검증 가능한 계획으로 표현할 때

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| 필요한 Agent를 놓침 | route recall 평가·fallback·confidence threshold |
| 존재하지 않는 Agent 선택 | registry allowlist |
| 과도한 계획 생성 | stage·call·token·시간 상한 |
| 같은 Agent 반복 | completed task ID와 중복 감지 |
| 동적 graph 재현 불가 | plan·Agent version·trace 저장 |

## Dynamic Plan, Magentic, Workflow Search의 차이

| 구조 | 언제 계획하는가? | 핵심 |
|---|---|---|
| Dynamic Plan | 요청 실행 시작 또는 stage 사이 | 현재 요청에 맞춘 제한된 graph 생성 |
| Magentic | 실행 중 진행 상태를 보며 반복 | Task·Progress Ledger와 stall 기반 재계획 |
| Workflow Search·AFlow | 주로 설계·최적화 단계 | 검증 세트에서 후보 workflow 자체를 탐색 |

이 예제는 학습되는 DMoA Router나 AFlow를 복제하지 않습니다. 운영 시스템에서 필요한 최소한의 “동적 선택 + 결정적 검증” 경계를 보여 줍니다.
