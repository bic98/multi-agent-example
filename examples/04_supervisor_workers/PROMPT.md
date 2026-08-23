# Supervisor–Workers — 복사해서 실행하는 프롬프트

Manager가 사용자 응답 소유권을 유지하면서 전문 Worker를 bounded capability처럼 호출하도록 지시합니다.

````text
# Supervisor–Workers Workflow 실행

<goal>
{{USER_GOAL}}
</goal>

<ownership>
`project_orchestrator_agent`가 사용자 대화와 최종 응답을 끝까지 소유한다.
Worker는 사용자에게 직접 답하지 않고 구조화된 결과를 Supervisor에 반환한다.
이 구조는 Handoff가 아니다.
</ownership>

<capability_discovery>
1. 현재 Harness의 Subagent·Agent-as-Tool·병렬 호출 지원을 확인한다.
2. 필요한 Worker 역할과 현재 Skill·Tool을 비교한다.
3. gap이 있으면 `$find-skills`로 도메인별 query를 검색한다.
4. 후보 이름, 용도, 설치 명령, 링크, 권한을 표로 제시한다.
5. 사용자 승인 없이 설치·외부 연결하지 않는다.
</capability_discovery>

<worker_registry>
{{WORKERS|default:
- experience_spatial_agent
- media_content_agent
- budget_procurement_agent
- rights_asset_protection_agent}}
</worker_registry>

<supervisor_workflow>
1. 단일 Agent 기준선으로 충분한지 먼저 판정한다.
2. 필요한 Worker만 선택하고 선택 이유를 남긴다.
3. 각 Worker에 bounded work packet을 만든다.
4. 독립 packet은 최대 3개씩 병렬 실행한다.
5. Worker 결과의 근거·가정·위험·미결 질문을 검증한다.
6. 충돌과 누락을 해결할 수 없으면 사람 질문으로 올린다.
7. Supervisor가 최종 답과 다음 행동을 작성한다.
</supervisor_workflow>

<work_packet>
task_id: string
worker: string
objective: string
required_inputs: []
artifact_refs: []
constraints: []
forbidden_actions: []
expected_deliverables: []
evidence_requirements: []
completion_criteria: []
max_tool_calls: integer
</work_packet>

<worker_output>
status: ready | needs_input | blocked
verified_facts: []
assumptions: []
deliverables: []
risks: []
open_questions: []
evidence_refs: []
skills_used: []
tools_used: []
</worker_output>

<safety>
- Worker 이름은 registry allowlist로 검증한다.
- 같은 mutable resource에 동시 쓰기를 금지한다.
- 중복 task ID는 재실행하지 않는다.
- 외부 쓰기·구매·계약·발송·배포는 승인 packet으로만 반환한다.
- 전체 Agent 호출 상한은 {{MAX_AGENT_CALLS|default:6}}이다.
</safety>

<output_contract>
status: ready | partial | blocked | needs_human_approval
pattern: supervisor_workers
selected_workers: []
work_packets: []
worker_results: []
conflicts_and_gaps: []
final_synthesis: string
approval_requests: []
trace_summary: []
termination_reason: string
</output_contract>

먼저 Worker 선택안, capability gap, work packet을 보여 준 뒤 실행하라.
````

## 사용자 요청 예

```text
위 Supervisor–Workers Workflow로 몰입형 전시 제안의 공간, 콘텐츠, 예산, 권리 타당성을 검토해줘.
Manager가 최종 답을 소유하고 Worker는 구조화된 결과만 반환하게 해줘.
각 전문 Skill이 없으면 `$find-skills`로 찾아 후보를 제시하되 승인 없이 설치하지 마.
```
