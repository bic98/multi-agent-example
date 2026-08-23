# 프롬프트로 설계하는 Agent Harness와 Multi-Agent Workflow

Python 예제는 Runtime 내부가 어떻게 동작하는지 보여 줍니다. 하지만 실제 사용자는 코드를 먼저 작성하지 않고도, Tool·Skill·Subagent 기능이 있는 AI Harness에 긴 Markdown 프롬프트를 주어 Agent 역할과 협업 방식을 설계할 수 있습니다.

이 문서는 바로 복사해 사용할 수 있는 프롬프트 설계법을 설명합니다.

> **핵심 정의:** `Agent = Model + Agent Harness`

```text
Agent Harness
= 역할·지시 + Context 구성 + Tool 연결·실행
+ 상태·기억 + 권한·Policy + 실행 Loop
+ 입력·출력·완료 계약 + Trace·평가
```

프롬프트는 Harness 전체를 새로 구현하는 코드가 아닙니다. 이미 Tool, Skill, 파일, 브라우저, Subagent, 상태 관리 기능을 제공하는 Harness에 다음 내용을 선언하는 **실행 계약**입니다.

- 어떤 역할로 판단할지
- 어떤 Skill과 Tool을 사용할 수 있는지
- 무엇을 읽고 쓸 수 있는지
- 어떤 입력을 받고 어떤 산출물을 반환할지
- 언제 다른 Agent를 호출하거나 Handoff할지
- 무엇을 자동 실행하지 말아야 하는지
- 언제 완료·실패·사람 승인으로 종료할지

## 1. 프롬프트만으로 가능한 것과 불가능한 것

| 가능한 것 | Harness 지원 없이는 불가능한 것 |
|---|---|
| 역할·작업·출력 계약 선언 | 실제 파일·API·앱 실행 |
| 사용할 Tool·Skill의 선택 기준 제시 | 설치되지 않은 Tool의 임의 생성 |
| 순차·병렬·Handoff·검토 정책 지시 | 진짜 병렬 Subagent 생성 |
| 권한·승인·금지 행동 정의 | 운영체제 수준 sandbox·권한 부여 |
| 종료·예산·검증 기준 명시 | 영속 memory·checkpoint 구현 |

현재 Harness가 Subagent를 지원하지 않으면 역할극으로 순차 시뮬레이션할 수는 있지만, 이를 실제 Multi-agent 실행이라고 부르면 안 됩니다. 프롬프트는 반드시 실제 사용 가능한 기능을 먼저 확인하게 해야 합니다.

## 2. `$find-skills`를 이용한 능력 탐색

필요한 전문 능력이 현재 Skill catalog에 없거나 불확실할 때는 추측하지 말고 `$find-skills`로 탐색합니다.

프롬프트 안에 다음 규칙을 넣습니다.

```text
<capability_discovery>
1. 현재 Harness가 제공하는 Skill과 Tool 목록을 먼저 확인한다.
2. 필요한 능력이 이미 있으면 그 능력을 재사용한다.
3. 없거나 불확실하면 `$find-skills`로 구체적인 키워드를 검색한다.
4. 검색 결과는 이름, 용도, 설치 명령, 링크, 필요한 권한을 표로 제시한다.
5. Skill 설치는 외부 상태 변경이므로 사용자 승인 없이 실행하지 않는다.
6. 적합한 Skill이 없으면 일반 능력과 허용된 Tool로 진행하고 한계를 명시한다.
</capability_discovery>
```

검색 질문은 넓은 단어 하나보다 도메인과 작업을 함께 씁니다.

```text
$find-skills react performance
$find-skills spreadsheet budget analysis
$find-skills architectural drawing review
$find-skills video editing captions
$find-skills documentation api reference
$find-skills deployment docker ci-cd
```

Skills CLI를 직접 쓸 수 있는 환경이라면 다음 명령과 대응합니다.

```bash
npx skills find "spreadsheet budget analysis"
npx skills add <owner/repo@skill>
npx skills check
npx skills update
```

공개 Skill catalog는 [skills.sh](https://skills.sh/)에서 탐색할 수 있습니다.

설치는 검색과 다릅니다. 프롬프트는 먼저 후보를 제시하고 승인을 기다리게 해야 합니다.

## 3. Skill과 Tool을 Agent에게 쥐여 주는 방법

Agent마다 모든 Tool을 주지 않습니다. 역할에 필요한 최소 능력만 노출합니다.

```yaml
agent_capabilities:
  required_skills:
    - purpose: 표 형식의 예산 비교
      discovery_query: spreadsheet budget procurement
      selected_skill: null
  allowed_tools:
    - read_project_files
    - inspect_spreadsheet
    - calculator
  approval_required_tools:
    - write_final_spreadsheet
    - send_external_message
  forbidden_actions:
    - purchase
    - payment
    - contract_confirmation
```

좋은 Tool·Skill 설명에는 다음이 들어갑니다.

- 무엇을 하는가?
- 언제 사용하고 언제 사용하지 않는가?
- 입력과 반환 형식은 무엇인가?
- 외부 쓰기·삭제·전송 같은 부작용이 있는가?
- 어떤 권한과 사람 승인이 필요한가?
- 실패 시 재시도 가능한가?

## 4. 복사해서 시작하는 Agent Builder 프롬프트

아래 프롬프트는 새로운 역할 하나를 설계할 때 사용하는 상위 템플릿입니다.

````markdown
# Agent Harness 설계 요청

다음 업무를 처리할 전문 Agent를 설계하고, 현재 Harness에서 안전하게 실행 가능한 범위까지 준비하라.

## 사용자 목표

{{USER_GOAL}}

## 설계할 Agent

- 이름: `{{AGENT_NAME}}`
- 핵심 책임: {{RESPONSIBILITY}}
- 호출 조건: {{WHEN_TO_USE}}
- 최종 사용자 응답 소유자: {{OWNER}}

<capability_discovery>
1. 현재 사용 가능한 Skill, Tool, Subagent, 파일·앱 연결을 조사한다.
2. 업무에 필요한 능력과 현재 능력을 비교해 capability gap을 만든다.
3. gap이 있으면 `$find-skills`를 사용해 `{{SEARCH_QUERY_1}}`, `{{SEARCH_QUERY_2}}`를 검색한다.
4. 후보 Skill의 이름, 용도, 설치 명령, 링크, 권한을 제시한다.
5. 설치·로그인·외부 연결은 사용자 승인 전에는 수행하지 않는다.
6. 적합한 Skill이 없으면 일반 능력으로 진행할 수 있는 범위와 한계를 적는다.
</capability_discovery>

<agent_harness>
Model은 추론·응답·Tool 요청·다음 행동을 생성한다.
Harness는 다음을 담당한다.
- 역할·지시와 관련 context 구성
- 허용된 Skill·Tool만 노출
- Tool 호출 검증과 실제 실행
- 상태·기억·권한·승인·예산 관리
- 실행 결과를 다시 Model에 전달하는 loop
- 출력 계약·완료 조건·trace 검증
</agent_harness>

<input_contract>
- 입력 필드: {{INPUT_FIELDS}}
- 필수 근거: {{REQUIRED_EVIDENCE}}
- 누락값 처리: 추정하지 말고 `needs_input`과 질문을 반환
</input_contract>

<allowed_capabilities>
- 읽기: {{READ_TOOLS}}
- 분석·생성: {{ANALYSIS_TOOLS}}
- 쓰기: {{WRITE_TOOLS}}
- 사람 승인 필요: {{APPROVAL_TOOLS}}
- 금지: {{FORBIDDEN_ACTIONS}}
</allowed_capabilities>

<workflow>
1. 입력과 승인 상태를 검증한다.
2. 사실·사용자 발언·가정·제안을 분리한다.
3. 필요한 Skill·Tool만 선택한다.
4. Tool 실행 전 대상·범위·부작용·되돌리기 방법을 확인한다.
5. 결과를 출력 계약에 맞게 구조화한다.
6. 완료 조건을 검사한다.
</workflow>

<handoff_policy>
- Handoff 대상: {{HANDOFF_TARGETS}}
- 전달 packet: goal, completed_work, artifact_refs, verified_facts, open_questions, constraints, approval_state
- 전체 대화와 민감정보는 기본적으로 전달하지 않는다.
- Handoff는 대상 Agent가 다음 응답 소유권을 가져갈 때만 사용한다.
</handoff_policy>

<safety>
- 계약·구매·결제·외부 발송·공개·운영 배포는 승인 없이 실행하지 않는다.
- Tool이나 Skill이 없다고 가정하여 결과를 꾸며내지 않는다.
- 권리·비용·안전·법률 상태가 불명확하면 사람 검토로 올린다.
- 최대 시도 {{MAX_ATTEMPTS}}, 최대 Tool 호출 {{MAX_TOOL_CALLS}}를 넘지 않는다.
</safety>

<output_contract>
status: ready | needs_input | blocked | needs_human_approval
verified_facts: []
assumptions: []
deliverables: []
open_questions: []
risks: []
evidence_refs: []
skills_used: []
tools_used: []
handoff_to: []
approval_requests: []
completion_check: []
</output_contract>

## 먼저 반환할 것

실행 전에 다음 표를 먼저 작성하라.

1. Agent Harness 요약
2. 현재 사용할 수 있는 Skill·Tool
3. `$find-skills`가 필요한 capability gap
4. 자동 실행 가능 범위와 사람 승인 범위
5. 입력 누락 질문
````

## 5. Multi-agent 프롬프트를 설계하는 법

역할 프롬프트만 여러 개 만든다고 Multi-agent가 되지 않습니다. Orchestrator 프롬프트에 통신과 종료 계약도 넣어야 합니다.

```text
<multi_agent_contract>
- 공통 목표
- Agent roster와 구별되는 description
- Agent별 입력·출력·완료 조건
- Sequential·Parallel·Handoff·Group Chat 중 제어 방식
- context 전달 packet
- 결과 merge·conflict 규칙
- 최대 Agent 수·round·Handoff·비용·시간
- 성공·부분 성공·실패·사람 승인 종료 조건
</multi_agent_contract>
```

### 실제 Subagent가 없는 Harness의 처리

```text
현재 Harness가 실제 Subagent 생성이나 병렬 실행을 지원하지 않으면:
1. 실제 Multi-agent라고 주장하지 않는다.
2. 역할별 분석을 순차 시뮬레이션한다.
3. 각 역할 결과를 분리해 표시한다.
4. 동시 실행·독립 context가 없다는 제한을 밝힌다.
5. 필요하면 `$find-skills`로 orchestration·subagent 관련 Skill을 검색한다.
```

## 6. 프롬프트 예제 위치

### Agent별 Harness 프롬프트

각 Agent 폴더의 `PROMPT.md`를 그대로 복사해 사용할 수 있습니다.

- [`project_orchestrator_agent`](agents/project_orchestrator_agent/PROMPT.md)
- [`brief_proposal_agent`](agents/brief_proposal_agent/PROMPT.md)
- [`experience_spatial_agent`](agents/experience_spatial_agent/PROMPT.md)
- [`media_content_agent`](agents/media_content_agent/PROMPT.md)
- [`interactive_ai_agent`](agents/interactive_ai_agent/PROMPT.md)
- [`av_system_integration_agent`](agents/av_system_integration_agent/PROMPT.md)
- [`budget_procurement_agent`](agents/budget_procurement_agent/PROMPT.md)
- [`rights_asset_protection_agent`](agents/rights_asset_protection_agent/PROMPT.md)
- [`integration_qa_agent`](agents/integration_qa_agent/PROMPT.md)
- [`installation_operations_agent`](agents/installation_operations_agent/PROMPT.md)

### 패턴별 실행 프롬프트

각 실행 예제 폴더의 `PROMPT.md`는 Python 없이 해당 구조를 요청하는 복사형 프롬프트입니다.

- [Single](examples/00_single_agent_baseline/PROMPT.md)
- [Sequential](examples/01_sequential/PROMPT.md)
- [Parallel](examples/02_parallel/PROMPT.md)
- [Handoff](examples/03_handoff/PROMPT.md)
- [Supervisor–Workers](examples/04_supervisor_workers/PROMPT.md)
- [Hierarchical](examples/05_hierarchical/PROMPT.md)
- [Review–Refine](examples/06_review_refine/PROMPT.md)
- [Blackboard](examples/07_blackboard/PROMPT.md)
- [Debate–Jury](examples/08_debate_jury/PROMPT.md)
- [Dynamic Plan](examples/09_dynamic_plan/PROMPT.md)
- [Hybrid Stage-Gate](examples/10_hybrid_stage_gate/PROMPT.md)
- [Group Chat](examples/11_group_chat/PROMPT.md)
- [Magentic Ledger](examples/12_magentic_ledger/PROMPT.md)

## 7. 사용자에게 잘 와닿는 운영 방식

긴 프롬프트 전체를 매번 설명하기보다 다음 순서로 사용자 경험을 구성합니다.

1. 사용자는 자연어 목표를 말합니다.
2. Orchestrator가 필요한 역할과 capability gap을 보여 줍니다.
3. 필요한 Skill이 없으면 `$find-skills` 검색 후보를 제시합니다.
4. 사용자가 Skill 설치·외부 연결·쓰기 권한을 승인합니다.
5. Agent들이 계약된 순서 또는 병렬 구조로 작업합니다.
6. 최종 결과와 함께 사용한 Skill·Tool·근거·미해결 항목을 보여 줍니다.
7. 구매·외부 발송·배포 직전에는 다시 사람 승인을 받습니다.

이 방식이면 사용자는 Python Runtime을 몰라도 “어떤 전문가에게 어떤 도구를 주고, 누가 최종 책임을 지는가”를 프롬프트만으로 이해하고 제어할 수 있습니다.
