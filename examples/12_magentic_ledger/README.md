# 12. Magentic Ledger — 계획·진행 추적·정체 감지·재계획

> Manager가 Task Ledger와 Progress Ledger를 읽고 다음 전문 Agent를 선택하며, 진행이 멈추면 제한된 횟수로 재계획하는 동적 오케스트레이션입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 Specialist Skill 탐색, Ledger schema, stall·replan·호출 상한을 지시합니다.

[최종 통합본의 Magentic 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#8-magentic-orchestration)을 작고 검증 가능한 ledger loop로 구현했습니다.

## 제어 흐름

```mermaid
flowchart LR
    task([복합 목표]) --> manager[project_orchestrator_agent]
    manager --> taskLedger[(Task Ledger)]
    taskLedger --> select[다음 Agent 선택]
    select --> worker[전문 Agent]
    worker --> progress[(Progress Ledger)]
    progress --> complete{"모든 task 완료?"}
    complete -->|예| synthesis([Manager 최종 종합])
    complete -->|아니오| stalled{"진행 정체?"}
    stalled -->|아니오| manager
    stalled -->|예| limit{"replan 한도?"}
    limit -->|한도 내| replan[재계획]
    replan --> taskLedger
    limit -->|초과| stop([stall 종료])
```

![Magentic 패턴](../../assets/agent-orchestration-handbook/patterns/magentic.png)

![Magentic 기술 구조](../../assets/agent-orchestration-handbook/magentic-d2.png)

## 이 예제의 Task Ledger

```json
{
  "plan": [
    "experience_spatial_agent",
    "interactive_ai_agent",
    "av_system_integration_agent",
    "integration_qa_agent"
  ],
  "completed": [],
  "progress": [],
  "stalls": 0,
  "replans": 0
}
```

Manager는 남은 task 중 다음 Agent를 선택하고 `finish` 또는 `next_agent`를 구조화해 반환합니다.

```json
{
  "finish": false,
  "next_agent": "experience_spatial_agent",
  "instruction": "현재 목표를 공간 관점에서 검토하라"
}
```

## Progress와 정체 판단

Worker 결과는 Progress Ledger에 append됩니다. 직전 결과와 같은 `(agent, content)` fingerprint가 반복되면 stall count가 증가합니다.

종료 조건은 다음 중 하나입니다.

- Manager가 `finish: true` 반환
- `max_rounds` 도달
- `max_stalls`를 넘고 재계획 불가
- `max_replans` 소진
- 공유 `RunBudget` 소진
- 외부 취소·사람 escalation

단순 `TERMINATE` 문자열 하나에만 의존하지 않습니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`magentic_demo`](../../src/orchestration_lab/demo_suite.py)
- ledger loop: [`magentic_ledger`](../../src/orchestration_lab/patterns.py)
- Manager 결정: [`project_orchestrator_agent`](../../src/orchestration_lab/demo_agents.py)

## 실행

```bash
python examples/12_magentic_ledger/main.py
# 또는
orchestration-lab magentic
```

출력의 `metadata.completed`, `progress`, `stalls`, `replans`, `rounds`, `stop`을 확인하십시오.

## 적합한 경우

- 웹·파일·코드·검증처럼 여러 능력을 조합해야 하는 복합 작업
- 해결 절차를 시작 전에 모두 고정하기 어려운 조사·분석
- 실패나 새 정보에 따라 다음 Agent·계획을 바꿔야 할 때

## 피해야 할 경우

- 고정 Sequential로 충분한 짧은 절차
- 같은 mutable resource를 계속 수정하는 단일 병목 작업
- 평가·종료·예산 기준이 없는 개방형 대화

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| Manager의 잘못된 선택 | Agent roster·description·allowlist |
| 같은 행동 반복 | progress fingerprint·stall count |
| 끝없는 재계획 | `max_replans` |
| 호출·token 비용 폭증 | `max_rounds`·RunBudget·timeout |
| Ledger 오염 | 사실·가설·계획·완료를 분리 |
| 고위험 Tool 실행 | sandbox·Policy Gate·사람 승인 |

## 범위 주의

이 코드는 Magentic 패턴의 핵심인 Task Ledger, Progress Ledger, 다음 Agent 선택, 정체·재계획 상한을 설명하는 소형 구현입니다. Microsoft Agent Framework의 Magentic orchestration이나 AutoGen Magentic-One 전체 시스템을 복제하지 않습니다. 실제 프레임워크의 API와 상태 모델은 [최신 출처표](../../docs/SOURCES.md)에서 확인하십시오.
