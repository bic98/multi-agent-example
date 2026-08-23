# 11. Group Chat — 공유 대화와 화자 선택

> 여러 Agent가 공통 transcript를 보고 한 번에 한 명씩 발언하며, Selector와 종료 규칙이 다음 화자와 대화 완료를 제어하는 구조입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 참가자별 Skill, 화자 allowlist, context 요약과 round 상한을 정의합니다.

[최종 통합본의 Group Chat 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#7-group-chat-orchestration)을 결정적 round-robin 예제로 구현했습니다.

## 제어 흐름

```mermaid
flowchart LR
    task([공동 과제]) --> history[(공유 transcript)]
    history --> selector[화자 Selector]
    selector --> spatial[공간 Agent]
    selector --> content[콘텐츠 Agent]
    selector --> av[AV Agent]
    selector --> qa[QA Agent]
    spatial --> history
    content --> history
    av --> history
    qa --> history
    history --> done{"종료 predicate?"}
    done -->|아니오| selector
    done -->|예| output([최종 발언·대화 기록])
```

![Group Chat 패턴](../../assets/agent-orchestration-handbook/patterns/group-chat.png)

## 이 예제의 참가자

1. `experience_spatial_agent`
2. `media_content_agent`
3. `av_system_integration_agent`
4. `integration_qa_agent`

Selector는 현재 transcript 길이를 이용해 다음 Agent를 round-robin으로 선택합니다. 네 Agent가 각각 한 번 발언하면 종료합니다.

```python
def round_robin(transcript, agents):
    return agents[len(transcript) % len(agents)].spec.name


def one_turn_each(transcript):
    return len(transcript) >= len(participants)
```

## Group Chat은 Review–Refine과 다르다

| 구조 | 핵심 |
|---|---|
| Group Chat | 공유 기록, 다음 화자 선택, 대화 종료 |
| Review–Refine | Generator의 산출물을 Critic이 품질 기준으로 반복 평가 |

Group Chat 안에 Review–Refine 정책을 넣을 수 있지만 둘은 같은 개념이 아닙니다.

## Context 관리

모든 참가자가 전체 transcript를 계속 받으면 비용과 혼선이 커집니다. 프로덕션에서는 다음 계층을 분리합니다.

```text
최근 발언
+ 오래된 대화 요약
+ 승인된 결정
+ 미해결 쟁점
+ Artifact ref
```

Tool 결과·긴 문서·대형 JSON은 대화에 복붙하지 않고 파일·Artifact reference로 전달합니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`group_chat_demo`](../../src/orchestration_lab/demo_suite.py)
- 패턴 구현: [`group_chat`](../../src/orchestration_lab/patterns.py)

Runtime은 Selector가 반환한 이름이 참가자 registry에 있는지 확인하고 한 번에 한 Agent만 실행합니다.

## 실행

```bash
python examples/11_group_chat/main.py
# 또는
orchestration-lab group_chat
```

출력의 `metadata.speakers`, `metadata.rounds`, `metadata.stop`에서 실제 화자 순서와 종료 이유를 확인하십시오.

## 적합한 경우

- 설계·편집·제품 요구사항 검토 회의
- 여러 역할이 같은 논점을 순차적으로 보고 반응해야 할 때
- 반론·합의·공동 설명이 산출물의 일부일 때

## 피해야 할 경우

- 독립 작업을 병렬 실행하면 충분한 경우
- 긴 Artifact 공동 편집이 중심인 경우: Blackboard가 더 적합
- 명시적 평가 loop만 필요한 경우: Review–Refine이 더 작음

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| 대화가 끝나지 않음 | success predicate + `max_rounds` |
| 같은 Agent 반복 발언 | 연속 화자 제한·선택 history |
| 존재하지 않는 화자 | participant registry 검증 |
| context 비용 팽창 | 요약·window·Artifact ref |
| 합의가 사실처럼 보임 | deterministic evidence check와 소수 의견 보존 |

LLM Selector를 사용할 때도 화자 allowlist, 최대 round, 비용, 종료는 Runtime이 강제해야 합니다.
