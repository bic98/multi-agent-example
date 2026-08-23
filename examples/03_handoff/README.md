# 03. Handoff — 전문 Agent로 대화·작업 소유권 이전

> 현재 Agent가 요청의 성격을 판단해 다음 전문 Agent에게 현재 담당권을 넘기는 동적 라우팅 방식입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 route allowlist, confidence, 최소 Handoff packet을 복사형 프롬프트로 제공합니다.

[최종 통합본의 Handoff 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#6-handoff-orchestration)을 context policy와 허용 경로가 있는 실행 예제로 분리했습니다.

## Handoff의 핵심

Handoff는 여러 Agent가 같은 작업을 동시에 처리하는 Parallel 패턴이 아닙니다. 현재 응답과 작업을 소유한 Agent가 바뀝니다.

```mermaid
flowchart LR
    user([요청]) --> triage[project_orchestrator_agent]
    triage -->|예산·견적| budget[budget_procurement_agent]
    triage -->|권리·음원| rights[rights_asset_protection_agent]
    triage -->|센서·AI| interactive[interactive_ai_agent]
    triage -->|공간·동선| spatial[experience_spatial_agent]
    budget --> result([전문 Agent 응답])
    rights --> result
    interactive --> result
    spatial --> result
```

![Handoff 패턴](../../assets/agent-orchestration-handbook/patterns/handoff.png)

## Context window를 옮기는 것이 아니다

Handoff에서 모델의 context window 용량 자체가 이동하지 않습니다. Runtime이 다음 Agent 호출에 넣을 정보를 다시 구성합니다.

이 예제의 기본 `summary_handoff_policy`는 다음 packet만 전달합니다.

```json
{
  "handoff": {
    "from": "project_orchestrator_agent",
    "summary": "요청 분류 결과",
    "data": {"route_reason": "keyword_rule"},
    "path": ["project_orchestrator_agent"]
  }
}
```

실무 packet에는 goal, 완료 작업, artifact ref, open questions, 제약, 승인 상태를 포함하고 민감한 대화 원문은 수신 Agent 권한에 맞춰 필터링합니다.

![Handoff context policy](../../assets/agent-orchestration-handbook/kitchen-handoff-context-policy.png)

## Handoff와 Supervisor 비교

| 질문 | Handoff | Supervisor·Agent-as-Tool |
|---|---|---|
| 전문 Agent가 사용자에게 직접 답하는가? | 예 | 보통 아니오 |
| 최종 응답 소유자 | 대상 전문 Agent | Manager |
| specialist 입력 | 선별된 대화·상태 | Manager가 만든 bounded task |
| 대표 용도 | 고객지원·전문 상담·에스컬레이션 | 조사·계산·검증 위임과 중앙 종합 |

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`handoff_demo`](../../src/orchestration_lab/demo_suite.py)
- Handoff Runtime: [`handoff`, `summary_handoff_policy`](../../src/orchestration_lab/patterns.py)
- 허용 관계: [`project_orchestrator_agent/agent.json`](../../agents/project_orchestrator_agent/agent.json)

핵심 검증:

```python
if output.handoff_to not in registry:
    raise KeyError("unknown target")
if output.handoff_to not in agent.spec.can_handoff_to:
    raise PermissionError("handoff not allowed")
```

## 실행

```bash
python examples/03_handoff/main.py
# 또는
orchestration-lab handoff
```

기본 요청은 센서·인터랙션 키워드로 `interactive_ai_agent`를 선택합니다. 출력의 `metadata.path`와 `final.agent`에서 소유권 전환을 확인하십시오.

## 실패 위험과 안전장치

- 잘못된 라우팅: route enum·structured output·fallback Agent
- 무한 전달: `max_handoffs`
- 허용되지 않은 대상: Agent별 `can_handoff_to` allowlist
- context 과다 노출: 명시적 context policy
- 다음 턴 소유자 유실: `last_agent` 또는 `current_owner` 저장
- Tool call/ack 불일치: 프레임워크가 요구하는 message pair 보존

Handoff는 “보조 의견을 하나 받는 것”이 아니라 “현재 담당자를 바꾸는 것”일 때만 사용합니다.
