# 01. Sequential — 의존성이 있는 고정 파이프라인

> Agent가 정해진 순서로 실행되고, 앞 단계의 구조화 출력이 다음 단계의 입력이 되는 방식입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 요구 구조화 → 공간 → 콘텐츠 → QA를 긴 프롬프트 하나로 지시합니다.

[최종 통합본의 Sequential 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#4-sequential-orchestration)을 독립 실행 예제로 분할했습니다.

## 제어 흐름

```mermaid
flowchart LR
    input([요청]) --> brief[brief_proposal_agent]
    brief --> spatial[experience_spatial_agent]
    spatial --> content[media_content_agent]
    content --> qa[integration_qa_agent]
    qa --> output([최종 결과])
```

![Sequential 패턴](../../assets/agent-orchestration-handbook/patterns/sequential.png)

순서는 LLM이 추측하지 않고 Runtime 코드가 강제합니다. 각 Agent 결과는 `previous`와 `history`에 구조화되어 다음 Agent로 전달됩니다.

## 아이랩미디어 적용 시나리오

몰입형 전시 제안서를 다음 순서로 준비합니다.

1. `brief_proposal_agent`: 고객 문장을 요구·가정·질문으로 정규화
2. `experience_spatial_agent`: visitor journey와 공간 제약 작성
3. `media_content_agent`: 장면·asset·render 요구 작성
4. `integration_qa_agent`: 누락·충돌·인수 기준 검토

앞 단계가 실패하거나 계약을 만족하지 못하면 뒤 단계를 실행하지 않는 것이 프로덕션 규칙입니다.

## 입력·출력 계약

```text
WorkItem
  → AgentOutput[brief]
  → AgentOutput[spatial]
  → AgentOutput[content]
  → AgentOutput[qa]
```

각 단계는 원 요청 전체를 무작정 복사하는 대신 다음 정보를 받습니다.

- `original`: 최초 구조화 입력
- `previous`: 직전 Agent 결과
- `history`: 필요한 중간 산출물의 축약 목록
- 동일한 `trace_id`

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`sequential_demo`](../../src/orchestration_lab/demo_suite.py)
- 패턴 구현: [`sequential`](../../src/orchestration_lab/patterns.py)
- 공통 결과 계약: [`agent-result.schema.json`](../../schemas/agent-result.schema.json)

핵심 구조:

```python
current = item
for agent in agents:
    output = await agent.run(current, context)
    current = item.derive(data={"previous": output.to_dict()})
```

## 실행

```bash
python examples/01_sequential/main.py
# 또는
orchestration-lab sequential
```

## 적합한 경우

- 문서 추출 → 분석 → 작성 → 검토
- 번역 → 용어 검사 → 편집
- ETL·규정 검토·승인 절차
- 이전 결과가 없으면 다음 단계를 시작할 수 없는 업무

## 피해야 할 경우

- 하위 작업이 서로 독립적이어서 동시에 시작할 수 있을 때
- 요청마다 실행 순서가 크게 달라질 때
- 한 Agent로 충분한 짧은 작업

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| 앞 단계 오류가 뒤로 전파 | 단계별 schema·근거·gate 검증 |
| 단계 수만큼 latency 누적 | 독립 단계만 Parallel로 이동 |
| context가 계속 커짐 | 전체 대화 대신 필요한 결과만 전달 |
| 실패 후 중복 부작용 | 단계별 idempotency key와 checkpoint |

Trace의 `agent_started` 순서가 `brief → spatial → content → qa`인지 확인하면 코드가 설계 순서를 지켰는지 검증할 수 있습니다.
