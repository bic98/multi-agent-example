# Multi-Agent Orchestration Lab

[![CI](https://github.com/bic98/multi-agent-example/actions/workflows/ci.yml/badge.svg)](https://github.com/bic98/multi-agent-example/actions/workflows/ci.yml)

![멀티 에이전트 오케스트레이션](assets/agent-orchestration-handbook/multi-agent-orchestration-hero.png)

순차·병렬·Handoff·Supervisor·계층형·Review–Refine·Blackboard·Debate–Jury·Group Chat·Magentic형 ledger를 **API 키 없이 실행하고 비교하는 교육용 저장소**입니다. 2026-08-23 기준 공식 문서, 원본 GitHub 릴리스, 최신 논문을 교차검증했습니다.

핵심 결론은 하나입니다.

> 멀티에이전트는 기본값이 아니다. 단일 Agent 기준선을 먼저 만들고, 독립적인 workstream·전문화·context 격리·독립 검증이 실제 지표를 개선할 때만 Agent를 추가한다.

## 바로 실행하기

Python 3.11 이상에서 외부 서비스나 API 키 없이 실행됩니다.

```bash
git clone https://github.com/bic98/multi-agent-example.git
cd multi-agent-example
python -m pip install -e .
orchestration-lab parallel
python examples/10_hybrid_stage_gate/main.py
python -m unittest discover -s tests -v
```

Windows 전체 검증:

```powershell
.\scripts\verify.ps1
```

## 무엇이 들어 있나

- [최종 통합 Markdown](멀티에이전트_오케스트레이션_최종통합본.md): 개념·패턴·도식·선택 기준·실무 Agent prompt를 한 파일에 통합
- [`agents/`](agents/README.md): 아이랩미디어 업무 기준 10개 Agent별 역할 문서, JSON 계약, adapter 코드, 입출력 예
- [`examples/`](examples/README.md): 단일 기준선과 12개 오케스트레이션 패턴의 실행 예제
- [`src/orchestration_lab/`](src/orchestration_lab): 계약, trace, 공유 호출 예산, state 격리, 오케스트레이션 구현
- [`schemas/`](schemas): project context, Agent result, manifest, trace JSON Schema
- [`frameworks/`](frameworks/README.md): 최신 프레임워크 버전 교차표와 OpenAI Agents SDK 선택 예제
- [`docs/SOURCES.md`](docs/SOURCES.md): 공식 문서·GitHub 릴리스·논문과 검증일
- [`assets/agent-orchestration-handbook/`](assets/agent-orchestration-handbook): PNG와 편집 가능한 SVG·D2·PlantUML·Graphviz 원본

## 패턴 선택

| 작업 형태 | 먼저 선택할 패턴 | 이유 |
|---|---|---|
| 단계가 직전 결과에 의존 | Sequential | 순서를 코드로 보장 |
| 서로 독립인 조사·검토 | Parallel + Aggregator | wall-clock 단축과 context 격리 |
| 전문 Agent가 다음 대화를 소유 | Handoff | 담당권을 명시적으로 이전 |
| 총괄이 최종 답을 소유 | Supervisor / Agent-as-Tool | 중앙 정책·종합 유지 |
| 여러 독립 팀이 존재 | Hierarchical | 팀 context와 책임 경계 분리 |
| 품질 기준까지 반복 개선 | Review–Refine | evaluator와 종료 기준 분리 |
| 긴 산출물을 함께 갱신 | Blackboard | 대화 복사 대신 버전 artifact 사용 |
| 대안 비교와 판정 | Debate–Jury | 제안·비평·판정 역할 분리 |
| 진행에 따라 다음 작업이 변함 | Dynamic Plan / Magentic형 | ledger와 제한된 재계획 |

흐름이 고정되어 있거나 같은 mutable resource를 여러 Agent가 써야 한다면 단일 Agent 또는 결정적 workflow가 대개 더 낫습니다.

## 런타임이 강제하는 것

```mermaid
flowchart LR
    request[WorkItem] --> contract[AgentSpec 계약]
    contract --> budget{공유 호출 예산}
    budget --> runtime[Runtime]
    runtime --> isolated[격리된 병렬 state]
    runtime --> trace[append-only trace]
    isolated --> result[구조화 AgentOutput]
    result --> gate{종료·검증 gate}
    gate -->|통과| final[최종 산출물]
    gate -->|미통과·한도 내| runtime
    gate -->|한도 초과| stop[명시적 중단]
```

- Agent 이름·설명·입출력·허용 Handoff를 호출 전에 확인
- 병렬 branch에는 state 복사본을 주고 trace·호출 예산만 공유
- unknown Agent, 허용되지 않은 Handoff, 잘못된 planner stage를 거부
- Review, Group Chat, Blackboard, Magentic형 흐름에 최대 반복·stall·replan 상한 적용
- 모든 Agent 시작·완료·실패를 한 trace에 기록

## 선택적 OpenAI 라이브 예제

공식 OpenAI 문서의 현재 Handoff와 Agent-as-Tool 구분을 적용한 예제입니다. API 호출 비용이 발생하며 기본 CI에서는 실행하지 않습니다.

```bash
python -m pip install -e ".[openai]"
export OPENAI_API_KEY="..."
python frameworks/openai_agents_sdk/04_manager_as_tools.py
```

세부 사항은 [`frameworks/openai_agents_sdk/README.md`](frameworks/openai_agents_sdk/README.md)를 보십시오. Responses hosted Multi-agent는 2026-08-23 현재 GPT-5.6 계열 beta라 별도 파일로 격리했습니다. [공식 OpenAI 오케스트레이션 문서](https://developers.openai.com/api/docs/guides/agents/orchestration)는 Handoff를 전문 Agent가 응답 소유권을 가져가는 경우, Agent-as-Tool을 Manager가 최종 응답을 유지하는 경우로 구분합니다.

## 연구를 코드로 옮긴 기준

- 순차 의존성은 LLM에게 추측시키지 않고 edge로 강제
- 독립·bounded 작업만 병렬화하고 중앙 synthesizer 배치
- Handoff에는 전체 대화 대신 goal, 완료 작업, artifact ref, 미결 질문, 제약을 전달
- Agent 결과는 대화문이 아니라 version·근거·상태가 있는 artifact로 저장
- 가능한 검증은 deterministic test를 먼저 사용하고 LLM judge는 보조로 사용
- 최종 outcome과 전체 trace를 여러 trial에서 함께 평가

근거와 동료평가 여부는 [`docs/SOURCES.md`](docs/SOURCES.md)에 구분해 두었습니다.

## 라이선스

코드는 [MIT License](LICENSE)입니다. 외부 원본을 복사하지 않았으며 조사·링크·자산 관련 고지는 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 있습니다.
