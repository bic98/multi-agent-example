# 05. Hierarchical — 팀별 Supervisor와 상위 종합

> 상위 목표를 여러 팀으로 나누고, 각 팀의 Supervisor가 내부 Worker를 조정한 뒤 root Aggregator가 팀 산출물을 종합하는 구조입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 Creative·Delivery 팀의 Agent·Skill·context 계약을 선언합니다.

[최종 통합본의 Hierarchical 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#9-hierarchical-orchestration)을 Creative 팀과 Delivery 팀으로 구현했습니다.

## 제어 흐름

```mermaid
flowchart TD
    task([전체 전시 목표]) --> creativeLead[Creative Lead]
    task --> deliveryLead[Delivery Lead]

    creativeLead --> spatial[공간 Agent]
    creativeLead --> content[콘텐츠 Agent]
    creativeLead --> interaction[인터랙션 Agent]

    deliveryLead --> av[AV Agent]
    deliveryLead --> budget[예산 Agent]
    deliveryLead --> rights[권리 Agent]
    deliveryLead --> operations[운영 Agent]

    spatial --> creativeResult[Creative team artifact]
    content --> creativeResult
    interaction --> creativeResult

    av --> deliveryResult[Delivery team artifact]
    budget --> deliveryResult
    rights --> deliveryResult
    operations --> deliveryResult

    creativeResult --> root[project_orchestrator_agent]
    deliveryResult --> root
    root --> output([최종 project status])
```

![Hierarchical 패턴](../../assets/agent-orchestration-handbook/patterns/hierarchical.png)

## 이 예제의 팀 구조

### Creative team

- `creative_lead`: 목표를 공간·콘텐츠·인터랙션 task로 분해
- `experience_spatial_agent`
- `media_content_agent`
- `interactive_ai_agent`
- `creative_synthesizer`: 팀 결과를 하나의 creative artifact로 축약

### Delivery team

- `delivery_lead`: AV·예산·권리·운영 task를 분해
- `av_system_integration_agent`
- `budget_procurement_agent`
- `rights_asset_protection_agent`
- `installation_operations_agent`
- `delivery_synthesizer`: delivery risk와 readiness를 축약

상위 `project_orchestrator_agent`는 원시 대화 전체가 아니라 두 팀의 승인 가능한 artifact와 미해결 위험만 받습니다.

## 언제 계층이 필요한가?

- Agent 수가 많아 한 Supervisor의 관리 범위를 줄여야 할 때
- 도메인별 팀이 독립 context와 책임 경계를 가질 때
- 팀별 병렬 실행과 로컬 의사결정이 실제로 필요할 때
- 최종 결과 전에 팀 단위 quality gate가 있을 때

작은 작업에서 조직도처럼 계층만 늘리면 latency, token, 정보 손실만 증가합니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`hierarchical_demo`](../../src/orchestration_lab/demo_suite.py)
- 팀 계약: [`Team`](../../src/orchestration_lab/patterns.py)
- 계층 실행: [`hierarchical`](../../src/orchestration_lab/patterns.py)

각 `Team`은 이름, Supervisor, Worker registry, Aggregator를 가집니다.

```python
team = Team(
    name="creative_team",
    supervisor=creative_lead,
    workers=creative_workers,
    aggregator=creative_synthesizer,
)
```

## 실행

```bash
python examples/05_hierarchical/main.py
# 또는
orchestration-lab hierarchical
```

## Context 전달 원칙

```text
Root goal
  → 팀별 objective·constraints·output contract
  → Worker별 최소 task
  → 팀별 result·evidence·open risks
  → Root synthesis
```

상위 계층으로 전체 transcript를 올리지 말고 팀별 결정, Artifact ref, 근거, 실패, 미해결 질문을 요약해 전달합니다.

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| 중앙 Supervisor 단일 장애점 | checkpoint·resume·명시적 failure result |
| 계층 간 정보 손실 | 구조화 team output과 evidence ref |
| 관리 단계 latency | `max_team_concurrency`, `max_worker_concurrency` |
| 책임 중복·공백 | 팀별 input/output/completion contract |
| 잘못된 최종 종합 | 팀 gate와 root gate를 분리 |

“계층형이라 단일 장애점이 없다”는 설명은 틀립니다. 상위 Supervisor는 병목이 될 수 있으므로 checkpoint, timeout, 취소, 사람 escalation을 별도로 설계해야 합니다.
