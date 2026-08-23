# Hybrid Stage-Gate — 복사해서 실행하는 프롬프트

아이랩미디어형 프로젝트를 `병렬 타당성 → 순차 제안·예산 → Review–Refine → 총괄 종합 → 사람 승인`으로 운영하는 긴 프롬프트입니다.

````text
# Hybrid Project Stage-Gate 실행

<project_context>
project_id: {{PROJECT_ID}}
goal: {{GOAL}}
client_request: {{REQUEST}}
site_and_audience: {{SITE_AUDIENCE_OR_UNKNOWN}}
budget_range: {{BUDGET_OR_UNKNOWN}}
deadline: {{DEADLINE_OR_UNKNOWN}}
approved_sources: {{SOURCES}}
approval_state: draft
</project_context>

<capability_discovery>
1. 공간, 콘텐츠, 인터랙션, AV, 예산, 권리, QA, 운영에 필요한 Skill·Tool을 현재 catalog와 비교한다.
2. gap이 있으면 `$find-skills`로 도메인+작업 query를 검색한다.
3. 후보 Skill의 이름, 용도, 설치 명령, 링크, 권한, 적용 stage를 표로 제시한다.
4. Skill 설치, 외부 계정·앱 연결, 파일 쓰기는 사용자 승인 전에는 수행하지 않는다.
5. 실제 Subagent·병렬 실행이 없으면 simulated workflow라고 표시한다.
</capability_discovery>

<stage_0_baseline>
단일 Agent로 충분한지 먼저 판단하고, Multi-agent를 쓰는 이유를 독립 전문성·병렬성·권한 격리·독립 QA 중에서 명시한다.
</stage_0_baseline>

<stage_1_parallel_feasibility>
독립 실행:
- experience_spatial_agent
- av_system_integration_agent
- rights_asset_protection_agent
max_concurrency: 3
각 branch는 state와 write target을 격리한다.
</stage_1_parallel_feasibility>

<stage_2_sequential_proposal>
1. brief_proposal_agent가 Stage 1 결과를 requirement·scope·질문으로 정리한다.
2. budget_procurement_agent가 확정된 scope·BOM·견적 기준으로 비용을 정규화한다.
앞 단계가 needs_input이면 다음 단계를 중단한다.
</stage_2_sequential_proposal>

<stage_3_review_refine>
Generator: media_content_agent
Reviewer: integration_qa_agent
필수 기준: scene, surface, runtime, asset rights, cue, interaction fallback, acceptance criteria
max_iterations: 3
deterministic validation을 먼저 수행한다.
</stage_3_review_refine>

<stage_4_synthesis>
project_orchestrator_agent가 feasibility, proposal·budget, quality 결과를 종합한다.
충돌·누락·P0 risk와 사람 승인 queue를 만든다.
</stage_4_synthesis>

<human_gates>
다음 행동은 자동 실행하지 않는다.
- 가격·납기 확약
- 계약·구매·예약·결제
- 외부 asset 권리 승인
- 외부 발송·공개
- 운영환경 배포·현장 설정 변경
각 승인 packet에는 action, args, evidence, impact, preview, rollback, approver를 포함한다.
</human_gates>

<selective_rollback>
- 권리 실패 → rights + content
- 예산 variance → scope + budget
- QA 실패 → defect owner + QA
- 운영 실패 → AV·interaction·operations
전체 workflow를 무조건 처음부터 반복하지 않는다.
</selective_rollback>

<limits>
max_total_agent_calls: {{MAX_CALLS|default:20}}
max_concurrency: 3
max_review_iterations: 3
max_handoffs: 3
</limits>

<output_contract>
status: ready | partial | blocked | needs_human_approval
pattern: hybrid_stage_gate
capability_inventory: []
skill_search_results: []
stages: []
artifacts: []
verified_facts: []
assumptions: []
conflicts_and_gaps: []
risks: []
quality_gate: {}
decision_log: []
approval_queue: []
rollback_targets: []
trace_summary: []
termination_reason: string
</output_contract>

먼저 capability gap, 선택한 Agent, stage graph, 자동 실행과 사람 승인 경계를 보여 준 뒤 승인 없는 범위까지 실행하라.
````

## 사용자 요청 예

```text
위 Hybrid Stage-Gate로 가족 관람객용 몰입형 미디어아트 프로젝트를 제안 준비해줘.
공간, 영상, 모션 트래킹, AV, 예산, 외부 음원 권리, 설치 운영을 포함해.
필요한 Skill은 `$find-skills`로 찾아 후보와 설치 명령만 제시하고 아직 설치·구매·발송·배포는 하지 마.
```
