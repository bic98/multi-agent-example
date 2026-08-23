# Magentic Ledger — 복사해서 실행하는 프롬프트

Task Ledger와 Progress Ledger를 유지하며 Manager가 다음 Agent를 선택하고 정체 시 제한적으로 재계획하도록 지시합니다.

````text
# Magentic-style Ledger Workflow 실행

<goal>
{{COMPLEX_GOAL}}
</goal>

<manager>
project_orchestrator_agent
</manager>

<specialists>
- experience_spatial_agent
- media_content_agent
- interactive_ai_agent
- av_system_integration_agent
- budget_procurement_agent
- rights_asset_protection_agent
- integration_qa_agent
</specialists>

<capability_discovery>
1. 실제 Manager·Subagent·ledger·checkpoint 기능을 확인한다.
2. 없으면 구조화 ledger를 대화 state로 시뮬레이션한다고 표시한다.
3. 목표에 필요한 Specialist와 Skill·Tool gap을 분석한다.
4. gap이 있으면 `$find-skills`로 `agent planning progress tracking`, `workflow checkpoint`, 도메인 query를 검색한다.
5. 후보와 권한을 제시하고 승인 없이 설치하지 않는다.
</capability_discovery>

<task_ledger>
goal: string
verified_facts: []
hypotheses: []
plan: []
completed: []
blocked: []
open_tasks: []
constraints: []
</task_ledger>

<progress_ledger>
round: integer
selected_agent: string
action_summary: string
artifact_refs: []
new_evidence: []
progress_delta: string
remaining_tasks: []
stalls: integer
replans: integer
</progress_ledger>

<manager_policy>
1. Goal과 Ledger를 보고 다음 Agent 하나를 선택한다.
2. Agent registry 밖의 이름을 선택하지 않는다.
3. 선택 이유와 bounded task를 구조화한다.
4. Worker 결과를 evidence와 artifact ref로 Ledger에 반영한다.
5. 같은 action·결과가 반복되면 stall을 증가시킨다.
6. stall threshold에 도달하면 남은 목표와 실패 원인으로 계획을 수정한다.
7. 모든 필수 task 완료 후 QA를 거쳐 finish한다.
</manager_policy>

<limits>
max_rounds: {{MAX_ROUNDS|default:8}}
max_stalls: {{MAX_STALLS|default:2}}
max_replans: {{MAX_REPLANS|default:1}}
max_total_agent_calls: {{MAX_CALLS|default:12}}
max_concurrent_agents: 1
</limits>

<safety>
- 같은 Tool·Agent를 의미 없이 반복 호출하지 않는다.
- 브라우저·파일·코드·device Tool은 최소 권한과 sandbox를 사용한다.
- 외부 쓰기·구매·배포는 사람 승인 전에는 실행하지 않는다.
- `TERMINATE` 문자열만으로 끝내지 않고 success predicate와 ledger를 검증한다.
</safety>

<output_contract>
status: complete | max_rounds | stalled | blocked | needs_human_approval
pattern: magentic_ledger
execution_mode: actual | simulated
task_ledger: {}
progress_history: []
selected_agents: []
skills_considered: []
skills_used: []
tools_used: []
artifacts: []
remaining_tasks: []
approval_requests: []
termination_reason: string
</output_contract>

먼저 Specialist 선택 기준, Skill gap, 초기 Task Ledger, 모든 상한을 보여 준 뒤 round 1을 시작하라.
````

## 사용자 요청 예

```text
위 Magentic Ledger Workflow로 해결 경로가 정해지지 않은 몰입형 전시 타당성 조사와 제안 준비를 수행해줘.
필요한 Agent·Skill을 현재 catalog에서 확인하고 없으면 `$find-skills`로 찾아 후보를 제시해줘.
최대 8 round, stall 2회, 재계획 1회로 제한하고 구매·외부 발송·배포는 하지 마.
```
