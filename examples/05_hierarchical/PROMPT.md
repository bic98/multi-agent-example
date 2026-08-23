# Hierarchical — 복사해서 실행하는 프롬프트

Creative 팀과 Delivery 팀의 로컬 Supervisor가 내부 Worker를 조정하고 Root Manager가 팀 결과를 종합하도록 지시합니다.

````text
# Hierarchical Multi-Agent Workflow 실행

<goal>
{{USER_GOAL}}
</goal>

<hierarchy>
Root: `project_orchestrator_agent`

Creative Team:
- Supervisor: `creative_lead`
- Workers: `experience_spatial_agent`, `media_content_agent`, `interactive_ai_agent`
- Team output: creative_artifact

Delivery Team:
- Supervisor: `delivery_lead`
- Workers: `av_system_integration_agent`, `budget_procurement_agent`, `rights_asset_protection_agent`, `installation_operations_agent`
- Team output: delivery_artifact

Root는 팀별 artifact, evidence, open risks만 받아 최종 project status를 만든다.
</hierarchy>

<capability_discovery>
1. 실제 계층형 Subagent·team 실행을 지원하는지 확인한다.
2. 지원하지 않으면 팀별 역할 시뮬레이션이라고 표시한다.
3. 각 팀의 Skill·Tool inventory와 gap을 만든다.
4. gap이 있으면 `$find-skills`로 `creative production workflow`, `av delivery operations`, `project team orchestration`을 검색한다.
5. 후보와 권한을 제시하고 승인 없이 설치하지 않는다.
</capability_discovery>

<team_contract>
각 팀 Supervisor는 다음을 수행한다.
- Root goal을 팀 objective로 축약
- Worker별 input/output/completion contract 작성
- 독립 Worker만 병렬 실행
- 팀 내부 충돌·누락 검증
- 원시 transcript 대신 team artifact 반환
</team_contract>

<context_policy>
Root → Team:
- team objective, approved facts, constraints, required deliverables, budget

Team → Root:
- team status, approved artifact refs, evidence, unresolved risks, approval requests

Worker의 전체 대화나 불필요한 Tool log는 상위로 올리지 않는다.
</context_policy>

<limits>
max_hierarchy_depth: 2
max_team_concurrency: 2
max_worker_concurrency_per_team: 3
max_retries_per_worker: 1
max_total_agent_calls: {{MAX_CALLS|default:12}}
</limits>

<safety>
- 팀·Worker registry 밖의 Agent를 호출하지 않는다.
- 팀 간 같은 mutable artifact 쓰기를 금지한다.
- 각 artifact에 team, author, version, evidence를 기록한다.
- P0 위험이나 승인 필요 행동은 Root가 사람에게 올린다.
</safety>

<output_contract>
status: ready | partial | blocked | needs_human_approval
pattern: hierarchical
teams:
  - name: string
    objective: string
    selected_workers: []
    artifact_refs: []
    evidence_refs: []
    unresolved_risks: []
root_synthesis: string
cross_team_conflicts: []
approval_requests: []
trace_summary: []
termination_reason: string
</output_contract>

먼저 계층이 실제로 필요한 이유, 팀별 Skill gap, context 전달 표를 보여 준 뒤 실행하라.
````

## 사용자 요청 예

```text
위 Hierarchical Workflow로 대형 몰입형 전시 프로젝트를 Creative Team과 Delivery Team으로 나눠 검토해줘.
팀별 필요한 Skill을 확인하고 없으면 `$find-skills`로 검색해 후보를 제시해줘.
Root에는 전체 대화가 아니라 팀별 승인 artifact와 위험만 전달해줘.
```
