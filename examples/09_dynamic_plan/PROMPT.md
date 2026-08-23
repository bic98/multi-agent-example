# Dynamic Plan — 복사해서 실행하는 프롬프트

Planner가 현재 목표에 맞는 순차 stage와 병렬 Agent 집합을 만들고 Runtime이 계획을 검증하도록 지시합니다.

````text
# Dynamic Plan Workflow 실행

<goal>
{{USER_GOAL}}
</goal>

<available_agents>
{{AGENT_REGISTRY|default:
- brief_proposal_agent
- experience_spatial_agent
- media_content_agent
- interactive_ai_agent
- av_system_integration_agent
- budget_procurement_agent
- rights_asset_protection_agent
- integration_qa_agent}}
</available_agents>

<capability_discovery>
1. 현재 실제 Agent registry, Subagent, graph·workflow Skill을 확인한다.
2. 각 Agent의 필요한 Skill·Tool과 gap을 조사한다.
3. gap이 있으면 `$find-skills`로 `agent workflow routing`, `dynamic task planning`, 필요한 도메인 query를 검색한다.
4. 후보 이름, 용도, 설치 명령, 링크, 권한을 제시한다.
5. 사용자 승인 없이 설치하거나 새 Agent·Tool이 있다고 가정하지 않는다.
</capability_discovery>

<planner_contract>
Planner는 다음 JSON만 제안한다.
{
  "reason": "왜 이 구조인지",
  "stages": [
    ["동시에 실행 가능한 Agent"],
    ["다음 순차 stage Agent"]
  ]
}
</planner_contract>

<runtime_validation>
- registry 밖의 Agent를 거부한다.
- 빈 stage를 거부한다.
- max_stages: {{MAX_STAGES|default:5}}
- max_concurrency: {{MAX_CONCURRENCY|default:3}}
- max_total_agent_calls: {{MAX_CALLS|default:12}}
- 같은 Agent의 불필요한 반복을 거부한다.
- 선행 결과가 필요한 Agent를 같은 병렬 stage에 넣지 않는다.
- side effect Agent는 자동 stage에서 제외하고 사람 승인으로 보낸다.
</runtime_validation>

<execution>
1. Planner가 계획을 제안한다.
2. Runtime 검증 결과와 수정 사항을 보여 준다.
3. 각 stage는 이전 stage의 구조화 결과만 받는다.
4. 같은 stage의 Agent는 격리된 context에서 실행한다.
5. 각 stage 후 completeness와 budget을 검사한다.
6. QA 또는 deterministic validator를 마지막 stage에 둔다.
</execution>

<output_contract>
status: ready | partial | invalid_plan | blocked | needs_human_approval
pattern: dynamic_plan
proposed_plan: {}
validated_plan: {}
plan_corrections: []
stages:
  - index: integer
    agents: []
    results: []
skills_considered: []
skills_used: []
tools_used: []
final_deliverables: []
trace_summary: []
termination_reason: string
</output_contract>

먼저 capability inventory, proposed plan, Runtime validation을 보여 준 뒤 실행하라.
````

## 사용자 요청 예

```text
위 Dynamic Plan Workflow로 새 전시 요청에 필요한 Agent만 선택해서 실행 계획을 만들어줘.
현재 Skill·Agent registry를 확인하고 부족한 능력은 `$find-skills`로 찾아 후보를 제시해줘.
병렬 stage에는 실제로 독립적인 Agent만 넣고 마지막에는 QA를 배치해줘.
```
