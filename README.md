# 멀티 에이전트 오케스트레이션 — 실행형 통합 가이드

[![CI](https://github.com/bic98/multi-agent-example/actions/workflows/ci.yml/badge.svg)](https://github.com/bic98/multi-agent-example/actions/workflows/ci.yml)

![멀티 에이전트 오케스트레이션](assets/agent-orchestration-handbook/multi-agent-orchestration-hero.png)

> **핵심 정의:** 멀티 에이전트 시스템은 구분 가능한 두 개 이상의 Agent가 공통 또는 연결된 목표를 위해 명시적인 통신·작업 분배·상태 전달·종료 규칙에 따라 협업하는 시스템입니다.

이 저장소는 [멀티 에이전트 오케스트레이션 최종 통합본](멀티에이전트_오케스트레이션_최종통합본.md)의 개념·도식·실무 설계를 실제로 실행되는 코드와 패턴별 학습 문서로 나눈 실습판입니다. 순차·병렬·Handoff·Supervisor·계층형·Review–Refine·Blackboard·Debate–Jury·Group Chat·Magentic형 흐름을 같은 업무와 같은 Agent 계약으로 비교할 수 있습니다.

기준일은 **2026-08-23**이며, 기본 실습은 API 키·네트워크·유료 모델 없이 실행됩니다.

## 가장 먼저 기억할 원칙

> 멀티에이전트는 기본값이 아닙니다. 강한 단일 Agent 기준선을 먼저 만들고, 전문화·병렬성·context 격리·독립 검증이 측정 가능한 이득을 줄 때만 Agent를 추가합니다.

- 앞 단계 결과가 필요한 작업은 코드로 순서를 고정합니다.
- 서로 독립적인 bounded task만 병렬화합니다.
- Handoff는 전문 Agent가 다음 응답의 소유권을 가져갈 때 사용합니다.
- Manager가 최종 답을 책임해야 하면 Agent-as-Tool 또는 Supervisor를 사용합니다.
- 모든 반복은 성공 조건과 호출·시간·round·stall·replan 상한을 가집니다.
- 최종 답뿐 아니라 route, tool, state transition을 포함한 trace도 평가합니다.

## 읽는 순서

1. 이 README에서 Agent·Tool·Multi-agent의 경계와 패턴 선택법을 봅니다.
2. [프롬프트 설계 가이드](PROMPTING_GUIDE.md)에서 Tool·Skill·`$find-skills`를 쥐여 주는 방법을 봅니다.
3. [실행 예제 지도](examples/README.md)에서 문제에 맞는 패턴을 고릅니다.
4. 각 예제의 `PROMPT.md`를 복사해 코드 없이 실행하거나 Python 코드로 Runtime 내부를 확인합니다.
5. [Agent roster](agents/README.md)에서 역할별 `PROMPT.md`, 계약과 입출력 예를 확인합니다.
6. 더 깊은 이론과 시각 자료는 [최종 통합본](멀티에이전트_오케스트레이션_최종통합본.md)을 봅니다.
7. 제품별 현재 API와 논문 상태는 [출처·검증 기록](docs/SOURCES.md)을 확인합니다.

---

## 1. AI Agent, Agentic AI, Multi-agent system

| 용어 | 의미 |
|---|---|
| AI Agent | 추론하는 Model과 실행·도구·상태·정책을 담당하는 Harness가 결합된 실행 시스템 |
| Agentic AI | 계획, 도구 사용, 상태·기억, 피드백 루프 등 자율적 행동 특성을 가진 시스템 |
| Multi-agent system | 구분 가능한 여러 Agent가 통신·작업 분배·상태 전달·종료 규칙으로 협업하는 아키텍처 |
| Orchestration | Agent 실행 순서, 작업 분배, context 전달, 담당권, 결과 통합, 종료를 제어하는 방식 |
| Handoff | 현재 Agent가 다음 전문 Agent로 작업·대화 소유권을 넘기는 동적 라우팅 |

Agentic AI가 반드시 여러 Agent로 구성되는 것은 아닙니다. 하나의 Agent도 여러 단계를 계획하고 Tool을 호출하며 결과를 검토할 수 있습니다.

```text
Agent = Model + Agent Harness

Agent Harness
= 역할·지시 + Context 구성 + Tool 연결·실행
+ 상태·기억 + 권한·Policy + 실행 Loop
+ 입력·출력·완료 계약 + Trace·평가

Multi-agent system
= 2개 이상 구분된 Agent + 상호작용 Protocol
+ 공유 목표·작업 계약 + Orchestration·종료 조건
```

Model과 Harness의 책임을 분리해 보면 Agent의 작동이 선명해집니다.

| 구성 | 맡는 일 | 맡지 않는 일 |
|---|---|---|
| Model | 주어진 context를 해석하고 응답·Tool 요청·다음 행동을 생성 | 파일·API의 실제 실행, 영속 상태, 권한 승인 |
| Agent Harness | 지시와 context 조립, Tool 제공·실행, 상태·기억, 권한·승인, 반복·종료, trace 관리 | 문제를 의미적으로 추론해 다음 행동 내용을 생성하는 일 |

모델만으로는 Agent가 아닙니다. 모델은 텍스트나 구조화된 행동 요청을 만들 뿐이고, Harness가 이를 안전하게 실행·관찰하여 다시 모델에 돌려주는 loop를 만들 때 Agent가 됩니다. 같은 Model을 사용해도 Harness의 지시·Tool·상태·권한·완료 계약이 다르면 서로 다른 Agent로 동작할 수 있습니다.

### 멀티에이전트 성립 조건

| 조건 | 확인 질문 |
|---|---|
| 구분된 Agent 정체성 | Agent마다 이름·역할·지시·Tool·권한 또는 상태가 구분되는가? |
| 공통 목표와 작업 계약 | 무엇을 함께 완성하고 각 Agent가 무엇을 책임지는가? |
| 상호작용 Protocol | 메시지, Agent-as-Tool, Handoff, 공유 Artifact 중 무엇을 사용하는가? |
| 정보 전달 계약 | 어떤 요약·근거·파일·구조화 state를 누구에게 전달하는가? |
| 조정과 종료 규칙 | 누가 다음 Agent를 선택하고 결과를 합치며 언제 중단·승인하는가? |

![단일 Agent와 Multi-agent의 경계](assets/agent-orchestration-handbook/kitchen-multi-agent-boundary-guide.png)

## 2. Tool Calling과 Agent Runtime

LLM은 외부 함수를 직접 실행하는 운영체제가 아닙니다. 모델은 호출할 Tool과 인수를 제안하고, Agent Harness 안의 Runtime이 스키마·권한·정책을 확인한 뒤 실제 함수·API·MCP 서버를 실행합니다.

```mermaid
flowchart LR
    user([사용자 요청]) --> runtime[Agent Runtime]
    runtime --> model[LLM]
    model --> decision{"Tool이 필요한가?"}
    decision -->|아니오| answer[응답 생성]
    decision -->|예| request[Tool 호출 요청]
    request --> policy[Schema·권한·승인 검사]
    policy --> tool[Tool 실행]
    tool --> observation[실행 결과]
    observation --> runtime
    runtime --> model
    answer --> runtime
    runtime --> user
```

| 구성 요소 | 책임 |
|---|---|
| LLM | Tool 선택, 인수 생성, 결과 해석, 다음 행동 판단 |
| Harness의 Runtime | 호출 검증, 권한, 타임아웃, 재시도, 감사 로그, 실제 실행 |
| Tool | 검색·파일·DB·사내 API처럼 제한된 기능 수행 |
| Policy Gate | 결제·삭제·구매·외부 전송·배포 같은 민감 행동의 승인 |

Skill은 `name`과 `description`으로 선택된 뒤 절차 문서와 필요한 리소스를 읽어 현재 Agent의 작업 방식을 바꾸는 패키지에 가깝습니다. MCP Tool은 이름·설명·입력 스키마를 보고 구조화된 호출을 만들며, 실제 기능은 Runtime과 MCP 서버가 실행합니다.

![Skill과 MCP Tool 선택](assets/agent-orchestration-handbook/kitchen-capability-selection.png)

## 3. Multi-agent가 아닌 경우

| 구성 | 기본 판정 | 이유 |
|---|---|---|
| 한 Agent가 검색·파일·DB Tool을 여러 개 사용 | 단일 Agent | 행동 주체와 작업 소유권이 하나 |
| 같은 Agent에 Prompt를 여러 번 연속 입력 | 단일 Agent 또는 일반 Workflow | 별도 Agent 정체성·상호작용 계약이 없음 |
| 여러 모델이 독립 답을 만들고 사람이 직접 선택 | 병렬 샘플링·앙상블 | Agent 간 통신·결과 조정이 없음 |
| Manager가 전문 Agent에 작업을 배정하고 결과를 종합 | Multi-agent | 역할·전달·조정·종료가 명시됨 |
| 현재 Agent가 전문 Agent에 담당권과 상태를 Handoff | Multi-agent | Agent 정체성과 작업 소유권이 전환됨 |

---

## 4. 오케스트레이션 패턴 전체 지도

```mermaid
flowchart TD
    orchestration[Multi-agent Orchestration]
    base[기본 제어 흐름]
    extension[확장 설계]
    advanced[연구·응용 구조]

    orchestration --> base
    orchestration --> extension
    orchestration --> advanced

    base --> sequential[Sequential]
    base --> parallel[Concurrent]
    base --> handoff[Handoff]
    base --> groupChat[Group Chat]
    base --> magentic[Magentic]

    extension --> supervisor[Supervisor·Agent-as-Tool]
    extension --> hierarchical[Hierarchical]
    extension --> review[Review-Refine]
    extension --> hybrid[Hybrid Stage-Gate]

    advanced --> blackboard[Blackboard]
    advanced --> debate[Debate-Jury]
    advanced --> dynamic[Dynamic Routing]
    advanced --> moa[Mixture-of-Agents]
    advanced --> search[Workflow Search]
```

| 번호 | 실행 예제 | 핵심 제어 | 대표 위험 |
|---:|---|---|---|
| 00 | [Single-agent baseline](examples/00_single_agent_baseline/README.md) | 하나의 Agent가 전체 작업 수행 | 비교 기준 없이 구조만 복잡해짐 |
| 01 | [Sequential](examples/01_sequential/README.md) | 고정 순서로 결과 전달 | 오류 전파·누적 지연 |
| 02 | [Parallel fan-out/fan-in](examples/02_parallel/README.md) | 독립 branch 동시 실행 후 종합 | 상태 충돌·비용 증가 |
| 03 | [Handoff](examples/03_handoff/README.md) | 현재 담당권 이전 | 잘못된 route·전달 loop |
| 04 | [Supervisor–Workers](examples/04_supervisor_workers/README.md) | Manager가 배정·최종 종합 | Manager 병목 |
| 05 | [Hierarchical](examples/05_hierarchical/README.md) | 팀별 Supervisor와 root 종합 | 계층 지연·정보 손실 |
| 06 | [Review–Refine](examples/06_review_refine/README.md) | 생성·검토·수정 반복 | 무한 반복·검토 편향 |
| 07 | [Blackboard](examples/07_blackboard/README.md) | 버전이 있는 공유 Artifact | 동시 쓰기·오염된 상태 |
| 08 | [Debate–Jury](examples/08_debate_jury/README.md) | 독립 제안·비평·판정 | 동조 오류·Judge 편향 |
| 09 | [Dynamic Plan](examples/09_dynamic_plan/README.md) | 검증된 동적 stage 실행 | 잘못된 Agent 선택 |
| 10 | [Hybrid Stage-Gate](examples/10_hybrid_stage_gate/README.md) | 병렬→순차→검증→사람 승인 | gate 우회·책임 불명확 |
| 11 | [Group Chat](examples/11_group_chat/README.md) | 공유 대화와 화자 선택 | context 팽창·종료 지연 |
| 12 | [Magentic Ledger](examples/12_magentic_ledger/README.md) | Task·Progress Ledger와 재계획 | 반복 비용·Manager 의존 |

## 5. 패턴 선택 흐름

```mermaid
flowchart TD
    start([작업 분석]) --> baseline{"단일 Agent 기준선이 있는가?"}
    baseline -->|아니오| single[Single-agent baseline]
    baseline -->|예| fixed{"단계가 고정되고 순서 의존적인가?"}
    fixed -->|예| sequential[Sequential]
    fixed -->|아니오| independent{"하위 작업이 독립적인가?"}
    independent -->|예| parallel[Parallel + Aggregator]
    independent -->|아니오| ownership{"담당 Agent가 바뀌어야 하는가?"}
    ownership -->|예| handoff[Handoff]
    ownership -->|아니오| manager{"중앙 책임자가 최종 답을 소유해야 하는가?"}
    manager -->|예| supervisor[Supervisor·Agent-as-Tool]
    manager -->|아니오| shared{"공유 대화·Artifact가 필요한가?"}
    shared -->|대화| group[Group Chat]
    shared -->|산출물| board[Blackboard]
    shared -->|아니오| unknown{"해결 경로가 불명확한가?"}
    unknown -->|예| dynamic[Dynamic Plan·Magentic]
    unknown -->|아니오| quality{"반복 검증이 핵심인가?"}
    quality -->|예| review[Review-Refine]
    quality -->|아니오| custom[결정적 사용자 정의 Workflow]
```

![패턴 선택 지도](assets/agent-orchestration-handbook/kitchen-pattern-selection-guide.png)

## 6. Runtime이 강제하는 공통 계약

여기서 Runtime은 Agent Harness의 실행 계층입니다. 이 코드랩의 `AgentSpec`, `RunContext`, `RunBudget`, trace, pattern 함수가 교육용 Harness를 구성하고, `Agent` handler가 실제 Model 호출 자리를 대신합니다.

```mermaid
flowchart LR
    request[WorkItem] --> contract[AgentSpec]
    contract --> budget{공유 호출 예산}
    budget --> runtime[Runtime]
    runtime --> isolated[격리된 branch state]
    runtime --> trace[append-only trace]
    isolated --> result[AgentOutput]
    result --> gate{종료·검증 gate}
    gate -->|통과| final[최종 산출물]
    gate -->|한도 내 보완| runtime
    gate -->|한도 초과| stop[명시적 중단]
```

- `AgentSpec`: 이름, 설명, 입력·출력, 허용 Handoff, 부작용 범위
- `WorkItem`: 목표와 해당 Agent에 필요한 최소 상태
- `RunContext`: state, trace, 전체 workflow가 공유하는 호출 예산
- `AgentOutput`: content, structured data, status, Handoff, approval
- 병렬 branch: state는 복사하고 trace와 호출 예산만 공유
- 동적 route: 등록된 Agent allowlist와 최대 stage 수 검증
- 반복: pass predicate, `max_rounds`, `max_stalls`, `max_replans`로 종료

구현은 [`core.py`](src/orchestration_lab/core.py)와 [`patterns.py`](src/orchestration_lab/patterns.py)에 있습니다.

## 7. 아이랩미디어 Agent roster

아래 역할은 공개된 조직도가 아니라 전시·미디어아트 프로젝트의 기획–제작–통합–검수–운영 업무를 자동화 단위로 바꾼 구현 제안입니다.

| Agent | 핵심 책임 | 대표 산출물 | 기본 전달 대상 |
|---|---|---|---|
| [`project_orchestrator_agent`](agents/project_orchestrator_agent/AGENT.md) | 작업 분해·배정·충돌 조정·최종 종합 | project status, work packets, decision log | 모든 전문 Agent·인간 PM |
| [`brief_proposal_agent`](agents/brief_proposal_agent/AGENT.md) | 문의·RFP를 검증 가능한 요구로 구조화 | requirement matrix, 질문, 범위 옵션 | 공간·콘텐츠·기술·예산·권리 |
| [`experience_spatial_agent`](agents/experience_spatial_agent/AGENT.md) | 관람 동선·장면·공간·조명 설계 | visitor journey, zoning | 콘텐츠·인터랙션·AV |
| [`media_content_agent`](agents/media_content_agent/AGENT.md) | 영상·LED·프로젝션 제작 패키지 | storyboard, asset manifest, render spec | 권리·인터랙션·QA |
| [`interactive_ai_agent`](agents/interactive_ai_agent/AGENT.md) | 센서·AI 반응·상태·fallback | state machine, sensor mapping, API contract | AV·QA·운영 |
| [`av_system_integration_agent`](agents/av_system_integration_agent/AGENT.md) | AV·서버·센서·네트워크 통합 | BOM, signal flow, redundancy plan | 예산·QA·운영 |
| [`budget_procurement_agent`](agents/budget_procurement_agent/AGENT.md) | 견적 정규화·비용 변동·승인 준비 | cost sheet, quote comparison | 총괄·AV·인간 승인자 |
| [`rights_asset_protection_agent`](agents/rights_asset_protection_agent/AGENT.md) | 자산 권리·납품·배포 이력 | rights matrix, blocked assets, distribution log | 콘텐츠·QA·권리 담당 |
| [`integration_qa_agent`](agents/integration_qa_agent/AGENT.md) | 콘텐츠·SW·AV·공간·권리 통합 검증 | test matrix, defect log, go/no-go | 결함 담당 Agent·PM |
| [`installation_operations_agent`](agents/installation_operations_agent/AGENT.md) | 설치·시운전·운영 인계·장애 대응 | runbook, commissioning, rollback log | QA·AV·SW·현장 책임자 |

공통 입력·출력은 [`schemas/`](schemas)에서 JSON Schema로 확인할 수 있습니다. 처음부터 10개 Agent를 모두 자동화하지 않고, 총괄·제안·권리·QA 네 역할로 기준선을 만든 뒤 반복 업무와 평가 데이터가 확보된 영역부터 확장하는 것을 권장합니다.

## 8. 코드 없이 프롬프트로 실행하기

Python을 몰라도 Tool·Skill·Subagent 기능이 있는 Harness에 Markdown 프롬프트를 붙여 넣어 같은 구조를 사용할 수 있습니다.

1. [PROMPTING_GUIDE.md](PROMPTING_GUIDE.md)의 Agent Builder 프롬프트로 Harness 계약을 만듭니다.
2. 각 Agent 폴더의 `PROMPT.md`로 역할·허용 Skill·Tool·Handoff·출력 계약을 정의합니다.
3. 각 예제 폴더의 `PROMPT.md`로 Sequential·Parallel·Handoff 같은 협업 방식을 지시합니다.
4. 필요한 능력이 없으면 `$find-skills`로 구체적인 query를 검색하고, 후보·설치 명령·권한을 보여 준 뒤 사용자 승인을 받습니다.

예:

```text
examples/02_parallel/PROMPT.md의 계약으로 이 전시 brief를 분석해줘.
현재 공간·콘텐츠·센서·AV 관련 Skill과 Tool을 먼저 확인해.
부족한 능력은 `$find-skills`로 찾아 후보만 제시하고 승인 없이 설치하지 마.
실제 병렬 Subagent를 지원하지 않으면 순차 시뮬레이션이라고 명시해.
```

프롬프트는 실제 Harness 기능을 대체하지 않습니다. Subagent·Tool 실행·상태·권한 기능이 없는 환경에서는 역할 시뮬레이션까지만 가능하며 이를 실제 Multi-agent 실행이라고 표현하면 안 됩니다.

## 9. Python으로 실행하기

Python 3.11 이상에서 실행합니다.

```bash
git clone https://github.com/bic98/multi-agent-example.git
cd multi-agent-example
python -m pip install -e .

orchestration-lab single
orchestration-lab sequential
orchestration-lab parallel
orchestration-lab handoff
orchestration-lab hybrid
```

개별 예제도 직접 실행할 수 있습니다.

```bash
python examples/02_parallel/main.py
python examples/06_review_refine/main.py
python examples/10_hybrid_stage_gate/main.py
```

각 실행은 최종 결과, 중간 Agent 출력, 시작·완료·실패 event, trace ID, 사용 호출 수와 최대 예산을 JSON으로 표시합니다.

## 10. 저장소 구성

```text
multi-agent-example/
├─ README.md
├─ PROMPTING_GUIDE.md       # 프롬프트로 Agent Harness를 설계하는 방법
├─ 멀티에이전트_오케스트레이션_최종통합본.md
├─ agents/                 # 10개 역할별 PROMPT·문서·manifest·adapter·예
├─ examples/               # 패턴별 PROMPT·학습 문서·Python 실행 코드
├─ src/orchestration_lab/  # Runtime·패턴·교육용 Agent
├─ schemas/                # Project·Agent·Trace 계약
├─ frameworks/             # 최신 SDK 교차표와 OpenAI 선택 예제
├─ docs/SOURCES.md         # 공식 문서·GitHub·논문·확인일
├─ tests/                  # 호출 예산·병렬 격리·Handoff·종료 검증
└─ assets/                 # PNG 폴백과 편집 가능한 SVG·D2·PlantUML 원본
```

## 11. 선택적 OpenAI 라이브 예제

OpenAI 공식 문서의 현재 소유권 구분을 적용했습니다.

- Handoff: 전문 Agent가 다음 사용자 응답을 소유
- Agent-as-Tool: Manager가 bounded specialist를 호출하고 최종 답을 계속 소유
- Responses hosted Multi-agent: 2026-08-23 현재 GPT-5.6 계열 beta이므로 별도 예제로 격리

```bash
python -m pip install -e ".[openai]"
export OPENAI_API_KEY="..."
python frameworks/openai_agents_sdk/04_manager_as_tools.py
```

자세한 내용은 [OpenAI 예제 README](frameworks/openai_agents_sdk/README.md)와 [공식 오케스트레이션 문서](https://developers.openai.com/api/docs/guides/agents/orchestration)를 참고하십시오.

## 12. 최신 연구를 코드와 프롬프트로 옮긴 기준

- 복잡한 완전 연결망보다 작은 방향성 graph와 선택적 feedback부터 평가
- 단일 Agent와 같은 예산·과제에서 비교
- 독립 작업만 병렬화하고 중앙 synthesizer 또는 verifier 배치
- 전체 대화 복사보다 요약·근거·Artifact ref 전달
- deterministic test·schema·checksum을 LLM judge보다 먼저 적용
- 정확도와 함께 비용·지연·timeout·일관성·종료 이유 측정

논문별 동료평가 상태와 숫자의 적용 범위는 [SOURCES.md](docs/SOURCES.md)에 분리했습니다.

## 13. 검증

```bash
python -m unittest discover -s tests -v
python scripts/check_repo.py
```

Windows에서는 한 번에 실행할 수 있습니다.

```powershell
.\scripts\verify.ps1
```

검증 항목:

- 오프라인 예제 전체 실행
- 병렬 branch 동시 시작과 parent state 격리
- 전체 workflow 공유 호출 예산
- Handoff 소유권과 허용 대상
- 동적 plan allowlist
- Review 반복 종료와 pass signal
- Agent manifest·example 계약
- Markdown 내부 링크·이미지·JSON 유효성

## 라이선스와 출처

코드는 [MIT License](LICENSE)입니다. 외부 저장소의 긴 코드·Prompt·데이터를 복사하지 않았으며, 제품 버전·공식 원본·논문과 자산 고지는 [SOURCES.md](docs/SOURCES.md)와 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)에 있습니다.
