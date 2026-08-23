# Single-Agent Baseline — 복사해서 실행하는 프롬프트

Python 없이 하나의 Agent Harness로 기준선을 만드는 프롬프트입니다. Multi-agent를 요청하기 전에 같은 과제를 이 프롬프트로 실행하고 품질·호출·시간을 기록하십시오.

````text
# Single-Agent Baseline 실행

다음 작업을 하나의 Agent로 수행하라.

<goal>
{{USER_GOAL}}
</goal>

<architecture>
Agent = Model + Agent Harness다.
이번 실행에서는 Subagent를 만들거나 역할을 여러 Agent로 분리하지 않는다.
Model은 추론·응답·Tool 요청을 생성한다.
Harness는 지시, context, Skill·Tool, 상태, 권한, loop, 출력과 종료를 관리한다.
</architecture>

<capability_discovery>
1. 현재 사용 가능한 Skill과 Tool을 확인한다.
2. 목표 수행에 필요한 능력과 현재 능력의 gap을 적는다.
3. 필요한 Skill이 없으면 `$find-skills`로 구체적인 도메인+작업 query를 검색한다.
4. 후보의 이름, 용도, 설치 명령, 링크, 권한을 보여 준다.
5. 사용자 승인 없이 Skill을 설치하거나 외부 계정을 연결하지 않는다.
6. 적합한 Skill이 없으면 일반 능력으로 수행 가능한 범위와 한계를 밝힌다.
</capability_discovery>

<allowed_capabilities>
- 읽기·분석은 현재 허용된 Tool 안에서 수행한다.
- 파일 쓰기·외부 전송·구매·배포는 사용자 승인 전에는 하지 않는다.
- Tool이 없거나 실행하지 못한 결과를 꾸며내지 않는다.
</allowed_capabilities>

<workflow>
1. 목표, 입력, 성공 기준, 누락 정보를 정리한다.
2. 하나의 Agent plan을 만든다.
3. 필요한 Skill·Tool만 선택한다.
4. action → observation → state update를 반복한다.
5. 근거와 가정을 분리한다.
6. 출력 계약과 성공 기준을 검사한다.
</workflow>

<limits>
max_tool_calls: {{MAX_TOOL_CALLS|default:8}}
max_iterations: {{MAX_ITERATIONS|default:6}}
stop_on_repeated_failure: true
</limits>

<output_contract>
status: ready | needs_input | blocked | needs_human_approval
plan: []
skills_considered: []
skills_used: []
tools_used: []
verified_facts: []
assumptions: []
deliverables: []
open_questions: []
risks: []
evidence_refs: []
termination_reason: string
baseline_metrics:
  agent_count: 1
  tool_calls: integer
  iterations: integer
  elapsed_time_if_available: string | unknown
</output_contract>

먼저 capability inventory와 실행 plan을 보여 주고, 승인 없는 외부 행동이 없다면 계속 진행하라.
````

## 전시 설계 입력 예

```text
위 Single-Agent Baseline으로 가족 관람객을 위한 20분 몰입형 미디어아트 전시 제안의 요구사항, 공간 개념, 콘텐츠 개요, 기술 위험을 한 번에 정리해줘.
필요한 Skill이 없으면 `$find-skills`로 exhibition planning과 media art proposal을 검색해 후보만 제시해줘.
이 결과를 이후 Multi-agent 구조와 비교할 수 있도록 호출 수와 미해결 항목을 남겨줘.
```
