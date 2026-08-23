# 02. Parallel fan-out / fan-in — 독립 작업의 병렬 실행과 중앙 종합

> 같은 입력에서 서로 의존하지 않는 하위 작업을 동시에 실행하고, Aggregator가 결과를 정규화·충돌 조정·종합하는 방식입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 실제 병렬 지원 여부를 먼저 확인하고, 역할별 Skill이 없으면 `$find-skills`로 탐색합니다.

[최종 통합본의 Concurrent 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#5-concurrent-orchestration)을 실제 `asyncio` 병렬 실행으로 옮겼습니다.

## 제어 흐름

```mermaid
flowchart LR
    request([공통 요청]) --> distributor[Fan-out]
    distributor --> spatial[공간 Agent]
    distributor --> content[콘텐츠 Agent]
    distributor --> interaction[인터랙션 Agent]
    distributor --> av[AV Agent]
    spatial --> aggregator[총괄 Aggregator]
    content --> aggregator
    interaction --> aggregator
    av --> aggregator
    aggregator --> result([통합 결과])
```

![Concurrent 패턴](../../assets/agent-orchestration-handbook/patterns/concurrent.png)

## 이 예제의 독립 branch

- `experience_spatial_agent`: 동선·장면·공간 제약
- `media_content_agent`: 콘텐츠·asset·render 요구
- `interactive_ai_agent`: 센서·상태·fallback
- `av_system_integration_agent`: 장비·신호·서버·예비 경로

이 네 검토는 같은 초기 brief로 시작할 수 있으므로 병렬화합니다. `project_orchestrator_agent`는 모든 branch가 끝난 뒤 결과를 하나의 프로젝트 상태로 합칩니다.

## 상태 격리

병렬 branch는 parent `RunContext.state`를 직접 공유하지 않습니다.

```text
Parent context
  ├─ fork → Spatial state copy
  ├─ fork → Content state copy
  ├─ fork → Interaction state copy
  └─ fork → AV state copy

공유: trace, RunBudget
격리: mutable state
```

따라서 한 Agent가 state를 수정해도 다른 branch와 parent에 자동 반영되지 않습니다. 결과 통합은 Aggregator 단계에서 명시적으로 수행합니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`parallel_demo`](../../src/orchestration_lab/demo_suite.py)
- fan-out/fan-in: [`parallel`, `fan_out_fan_in`](../../src/orchestration_lab/patterns.py)
- context fork·공유 budget: [`RunContext`, `RunBudget`](../../src/orchestration_lab/core.py)

핵심 구조:

```python
results = await asyncio.gather(
    *(agent.run(branch_item, context.fork()) for agent in agents)
)
final = await aggregator.run(item_with(results), context)
```

## 실행

```bash
python examples/02_parallel/main.py
# 또는
orchestration-lab parallel
```

## 적합한 경우

- 여러 출처·지역·후보·관점의 독립 조사
- 공간·기술·비용·권리의 동시 타당성 검토
- 테스트 샤딩과 독립 원인 분석
- 전체 wall-clock 단축이 중요한 작업

## 피해야 할 경우

- B가 A의 결과를 기다려야 하는 작업
- 여러 Agent가 같은 파일·DB row·운영 설정을 동시에 수정
- 결제·구매·배포처럼 순서와 승인이 필요한 부작용
- 하나의 느린 외부 작업이 전체 시간을 지배하는 경우

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| 동시 쓰기 충돌 | branch state와 output key 격리 |
| 호출·token 비용 급증 | `max_concurrency`와 공유 `RunBudget` |
| 일부 branch timeout | `all`·`quorum`·`first-valid` 정책 명시 |
| 결과 간 모순 | Aggregator가 출처·단위·불일치를 보존 |
| 집단 오류 증폭 | 중앙 verifier 또는 deterministic test |

Trace에서 여러 `agent_started`가 첫 `agent_finished`보다 먼저 기록되는지 확인하면 실제 병렬 시작 여부를 검증할 수 있습니다.
