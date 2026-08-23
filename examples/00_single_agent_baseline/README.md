# 00. Single-agent baseline — 멀티에이전트 이전의 기준선

> 하나의 Agent가 목표·도구·상태를 이용해 전체 작업을 처리하는 가장 작은 실행 구조입니다.

[최종 통합본의 Agent·Multi-agent 경계](../../멀티에이전트_오케스트레이션_최종통합본.md#2-agentic-ai와-multi-agent-system)를 실행 가능한 비교 기준으로 옮긴 예제입니다.

## 왜 먼저 실행하는가?

Agentic AI가 반드시 여러 Agent로 구성될 필요는 없습니다. 하나의 Agent도 계획, Tool Calling, 상태 관리, 피드백 반복을 수행할 수 있습니다. 단일 기준선 없이 Multi-agent 구조부터 만들면 품질 개선인지 단순한 호출 증가인지 판단할 수 없습니다.

```text
Agent
= 모델 + 역할·지시 + 허용 Tool + 상태·기억
+ 권한 + 입력·출력·완료 계약
```

## 제어 흐름

```mermaid
flowchart LR
    request([사용자 목표]) --> agent[brief_proposal_agent]
    agent --> decide{"추가 행동이 필요한가?"}
    decide -->|예| act[Tool·상태 갱신]
    act --> agent
    decide -->|아니오| result([AgentOutput])
```

이 예제에서는 `brief_proposal_agent` 하나가 요구사항 구조화 결과를 반환합니다. Tool이 여러 개 붙더라도 작업 소유자가 하나라면 여전히 단일 Agent입니다.

## Multi-agent와의 경계

| 구성 | 판정 | 이유 |
|---|---|---|
| 한 Agent가 검색·DB·파일 Tool 사용 | 단일 Agent | 판단과 최종 책임이 하나 |
| 같은 Agent를 여러 턴 실행 | 단일 Agent | 별도 Agent 정체성과 전달 계약이 없음 |
| 여러 모델 답을 사람이 직접 선택 | 병렬 샘플링 | Agent 간 상호작용·조정이 없음 |
| Manager가 전문 Agent에 작업을 배정·종합 | Multi-agent | 역할·전달·종료 계약이 있음 |
| 현재 Agent가 전문 Agent에 Handoff | Multi-agent | 현재 작업 소유자가 전환됨 |

![단일 Agent와 Multi-agent 경계](../../assets/agent-orchestration-handbook/kitchen-multi-agent-boundary-guide.png)

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 시나리오 구성: [`single_agent_demo`](../../src/orchestration_lab/demo_suite.py)
- Agent 계약과 실행: [`core.py`](../../src/orchestration_lab/core.py)
- 교육용 역할: [`demo_agents.py`](../../src/orchestration_lab/demo_agents.py)

핵심 구조:

```python
agent = build_demo_agent("brief_proposal_agent")
output = await agent.run(WorkItem(task), context)
```

## 실행

```bash
python examples/00_single_agent_baseline/main.py
# 또는
orchestration-lab single
```

## 기준선에서 기록할 지표

- 요구사항 충족 여부와 근거성
- 호출 수·latency·token·비용
- 최종 산출물의 완전성
- 여러 trial의 성공률과 일관성
- Tool 오류·권한·종료 이유

## Multi-agent로 확장할 조건

다음 중 하나가 측정으로 확인될 때만 다음 예제로 이동합니다.

- 서로 독립적인 전문 검토를 병렬화하면 wall-clock이 줄어든다.
- 역할별 Tool·데이터·권한을 격리해야 한다.
- 생성자와 검토자를 분리하면 품질이 실제로 오른다.
- 전문 Agent가 사용자 대화를 직접 이어받아야 한다.
- 긴 작업을 팀·계층·공용 Artifact로 관리해야 한다.

작업이 짧고 역할이 중복되거나 평가 기준이 없다면 이 구조가 최종 답일 수 있습니다.
