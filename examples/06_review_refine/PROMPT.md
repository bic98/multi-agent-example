# Review–Refine — 복사해서 실행하는 프롬프트

Generator와 Reviewer를 분리하고 명시적 품질 기준과 반복 상한을 둔 프롬프트입니다.

````text
# Review–Refine Workflow 실행

<goal>
{{USER_GOAL}}
</goal>

<roles>
Generator: `media_content_agent`
Reviewer: `integration_qa_agent`
최종 응답 소유자: `project_orchestrator_agent` 또는 사용자 지정 Manager
</roles>

<capability_discovery>
1. 생성 업무와 검증 업무에 필요한 Skill·Tool을 따로 확인한다.
2. deterministic validator, schema, test, checksum Tool을 LLM 평가보다 먼저 찾는다.
3. gap이 있으면 `$find-skills`로 `content generation storyboard`, `quality assurance acceptance testing`, `schema validation`을 검색한다.
4. 후보와 설치·권한 정보를 제시하고 승인 없이 설치하지 않는다.
</capability_discovery>

<rubric>
필수 기준:
{{REQUIRED_CRITERIA}}

권장 평가 순서:
1. schema·필수 필드
2. deterministic test·checksum·lint
3. evidence와 requirement 추적성
4. LLM rubric
5. 사람 calibration이 필요한 주관 기준
</rubric>

<loop>
1. Generator가 draft v1과 evidence ref를 만든다.
2. deterministic validator를 실행한다.
3. Reviewer가 rubric별 pass/fail, score, 수정 가능한 failure list를 반환한다.
4. 모든 필수 기준이 pass면 종료한다.
5. 실패하면 failure list만 Generator에 전달해 새 revision을 만든다.
6. 같은 실패가 반복되면 stall로 종료한다.
</loop>

<limits>
max_iterations: {{MAX_ITERATIONS|default:3}}
pass_threshold: {{PASS_THRESHOLD|default:0.85}}
max_stalls: 1
max_total_tool_calls: {{MAX_TOOL_CALLS|default:12}}
</limits>

<review_output>
approved: boolean
score: number
criterion_results: []
deterministic_errors: []
evidence_gaps: []
required_changes: []
optional_improvements: []
</review_output>

<safety>
- Reviewer의 단순 칭찬을 pass로 사용하지 않는다.
- 최대 반복 도달 시 현재 draft를 성공으로 가장하지 않는다.
- 외부 발송·공개·배포는 승인된 final artifact만 대상으로 사람 승인을 받는다.
- Generator와 Reviewer가 같은 오류를 반복하면 다른 Tool·Skill·사람 검토를 요청한다.
</safety>

<output_contract>
status: ready | max_iterations | stalled | needs_input | needs_human_approval
pattern: review_refine
final_revision: string
approved: boolean
iteration_count: integer
revision_history: []
final_rubric_result: {}
remaining_failures: []
skills_used: []
tools_used: []
evidence_refs: []
termination_reason: string
</output_contract>

먼저 rubric, deterministic validator, Skill gap, 반복 상한을 보여 준 뒤 loop를 시작하라.
````

## 사용자 요청 예

```text
위 Review–Refine Workflow로 전시 영상 storyboard를 작성하고 QA해줘.
필수 기준은 장면 목적, 화면 ID, duration, asset 권리 상태, cue, 센서 fallback이 모두 있는 것이야.
필요한 생성·검증 Skill이 없으면 `$find-skills`로 후보를 제시해줘.
최대 3회까지만 수정하고 미통과 항목은 숨기지 마.
```
