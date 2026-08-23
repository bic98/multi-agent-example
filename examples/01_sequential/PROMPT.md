# Sequential — 복사해서 실행하는 프롬프트

앞 단계 결과가 다음 단계 입력인 `요구 구조화 → 공간 → 콘텐츠 → QA` 흐름을 프롬프트로 지시합니다.

````text
# Sequential Multi-Agent Workflow 실행

<goal>
{{USER_GOAL}}
</goal>

<architecture>
다음 네 Agent를 정해진 순서로 실행한다.
1. `brief_proposal_agent`
2. `experience_spatial_agent`
3. `media_content_agent`
4. `integration_qa_agent`

각 Agent = Model + 독립 Agent Harness다.
현재 Harness가 실제 Subagent를 지원하지 않으면 역할별 순차 시뮬레이션이라고 명시하고 결과를 분리한다.
</architecture>

<capability_discovery>
1. 네 역할에 필요한 문서·도면·콘텐츠·QA Skill과 Tool을 현재 catalog에서 확인한다.
2. gap이 있으면 실행 전에 `$find-skills`로 다음 query를 검색한다.
   - `requirements document analysis`
   - `architectural drawing exhibition`
   - `storyboard media content`
   - `integration testing acceptance`
3. 후보 Skill의 이름, 용도, 설치 명령, 링크, 권한을 제시한다.
4. 사용자 승인 없이 설치하지 않는다.
</capability_discovery>

<sequential_contract>
- Step N+1은 Step N의 output contract가 유효할 때만 시작한다.
- 전체 대화 대신 `original`, `previous`, `approved_facts`, `open_questions`, `artifact_refs`를 전달한다.
- 중간 실패 시 뒤 단계를 실행하지 않고 실패 Agent, 원인, 필요한 입력을 반환한다.
- 각 단계는 같은 `run_id`와 고유 `step_id`를 기록한다.
</sequential_contract>

<step_1_brief>
입력 요청을 requirement, assumption, question, exclusion으로 분류한다.
출력: requirement_matrix, clarification_questions, scope_options, evidence_refs
</step_1_brief>

<step_2_spatial>
승인된 requirement를 visitor journey, zoning, scene_location, spatial_constraints로 바꾼다.
검증되지 않은 치수·안전·법규는 review item으로 남긴다.
</step_2_spatial>

<step_3_content>
공간 장면을 storyboard, asset_manifest, render_spec, cue와 연결한다.
권리 미확인 asset은 blocked로 분리한다.
</step_3_content>

<step_4_qa>
요구–공간–콘텐츠 추적성, 누락, 충돌, 권리, fallback, acceptance criteria를 검토한다.
근거 없는 pass를 선언하지 않는다.
</step_4_qa>

<limits>
max_agent_calls: 4
max_retries_per_step: 1
stop_on_contract_failure: true
</limits>

<output_contract>
status: ready | needs_input | blocked | needs_human_approval
pattern: sequential
steps:
  - step_id: string
    agent: string
    status: string
    input_refs: []
    deliverables: []
    evidence_refs: []
    open_questions: []
final_deliverables: []
trace_summary: []
termination_reason: string
</output_contract>

먼저 Skill·Tool inventory와 4단계 입출력 표를 보여 준 뒤 실행하라.
````

## 전시 설계 입력 예

```text
위 Sequential Workflow로 “가족 관람객이 참여하는 20분 미디어아트 전시”를 요구 구조화 → 공간 동선 → 영상 장면 → 통합 QA 순서로 설계해줘.
필요한 Skill은 먼저 확인하고 없으면 `$find-skills`로 검색해 후보만 제시해줘.
앞 단계가 needs_input이면 뒤 단계를 진행하지 마.
```
