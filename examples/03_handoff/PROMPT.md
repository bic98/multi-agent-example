# Handoff — 복사해서 실행하는 프롬프트

Triage Agent가 요청을 분류하고 전문 Agent에게 다음 응답 소유권과 최소 context packet을 넘기도록 지시합니다.

````text
# Handoff Workflow 실행

<user_request>
{{USER_REQUEST}}
</user_request>

<architecture>
시작 Agent는 `project_orchestrator_agent`다.
허용 Handoff 대상:
- 예산·견적 → `budget_procurement_agent`
- 권리·음원·폰트 → `rights_asset_protection_agent`
- 센서·AI·모션 → `interactive_ai_agent`
- 공간·동선 → `experience_spatial_agent`
- AV·장비 → `av_system_integration_agent`
- 설치·운영 → `installation_operations_agent`

Handoff가 발생하면 대상 Agent가 다음 응답의 현재 소유자가 된다.
</architecture>

<capability_discovery>
1. 현재 Harness가 실제 Handoff·Subagent·last_agent 상태를 지원하는지 확인한다.
2. 없으면 역할 시뮬레이션이라고 표시하고 실제 소유권 전환을 주장하지 않는다.
3. 선택된 전문 영역의 Skill·Tool을 확인한다.
4. gap이 있으면 `$find-skills`로 해당 도메인+작업을 검색한다.
5. 후보의 이름, 설치 명령, 링크, 권한을 제시하고 승인 없이 설치하지 않는다.
</capability_discovery>

<routing_contract>
- route는 허용 대상 enum 중 하나 또는 `needs_clarification`이어야 한다.
- confidence가 {{CONFIDENCE_THRESHOLD|default:0.75}} 미만이면 질문한다.
- Triage Agent는 route 판단 중 외부 side effect를 실행하지 않는다.
- 한 요청에서 최대 Handoff는 2회다.
</routing_contract>

<handoff_packet>
goal: string
from_agent: string
to_agent: string
reason: string
completed_work: []
verified_facts: []
artifact_refs: []
open_questions: []
constraints: []
approval_state: string
sensitive_fields_removed: []
</handoff_packet>

<context_policy>
전체 대화와 Tool 로그를 그대로 넘기지 않는다.
대상 Agent가 작업을 이어가는 데 필요한 goal, 완료 작업, 근거, artifact ref, 미결 질문, 제약만 전달한다.
민감정보는 대상 Agent 권한에 맞춰 제거한다.
</context_policy>

<specialist_contract>
선택된 전문 Agent는 자신의 Skill·Tool 범위에서 요청을 처리한다.
범위 밖이면 허용 경로로만 다시 Handoff하거나 사람에게 escalation한다.
계약·구매·외부 발송·배포는 승인 없이 실행하지 않는다.
</specialist_contract>

<output_contract>
status: ready | needs_input | blocked | needs_human_approval
pattern: handoff
route: string
route_reason: string
confidence: number
handoff_path: []
current_owner: string
handoff_packet: {}
skills_considered: []
skills_used: []
tools_used: []
deliverables: []
open_questions: []
termination_reason: string
</output_contract>

먼저 route 후보와 confidence, 필요한 Skill gap을 보여 주고 Handoff를 실행하라.
````

## 사용자 요청 예

```text
외부 음원을 전시 영상에 넣어도 되는지 계약 범위와 승인 절차를 검토해줘.
위 Handoff Workflow로 담당 Agent를 선택하고, 관련 Skill이 없으면 `$find-skills`로 copyright licensing contract analysis를 검색해 후보를 제시해줘.
전체 대화가 아니라 최소 handoff packet만 전달해줘.
```
