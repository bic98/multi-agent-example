# Parallel Fan-out/Fan-in — 복사해서 실행하는 프롬프트

독립 전문 검토를 병렬 실행하고 중앙 Agent가 결과를 종합하도록 지시하는 프롬프트입니다.

````text
# Parallel Fan-out/Fan-in Workflow 실행

<goal>
{{USER_GOAL}}
</goal>

<architecture>
다음 독립 branch를 동시에 실행한다.
- `experience_spatial_agent`: 공간·동선
- `media_content_agent`: 콘텐츠·asset
- `interactive_ai_agent`: 센서·상태·fallback
- `av_system_integration_agent`: AV·서버·network

모든 branch가 끝난 뒤 `project_orchestrator_agent`가 결과를 종합한다.
각 Agent = Model + 격리된 Agent Harness다.
</architecture>

<capability_discovery>
1. 현재 Harness가 실제 Subagent와 병렬 실행을 지원하는지 확인한다.
2. 지원하지 않으면 순차 역할 시뮬레이션이며 실제 latency 병렬 이득이 없다고 밝힌다.
3. 각 역할의 Skill·Tool을 확인한다.
4. gap이 있으면 `$find-skills`로 `exhibition spatial`, `storyboard media`, `sensor interaction`, `av signal flow`를 검색한다.
5. 후보와 권한을 제시하고 승인 없이 설치하지 않는다.
</capability_discovery>

<independence_test>
병렬화 전에 각 branch가 다른 branch의 중간 결과 없이 시작 가능한지 확인한다.
의존성이 있으면 해당 작업을 병렬 branch에서 제거하고 후속 Sequential 단계로 이동한다.
</independence_test>

<parallel_safety>
- max_concurrency: 3
- branch별 context와 mutable state를 분리한다.
- 같은 파일·DB row·운영 설정에 동시에 쓰지 않는다.
- 외부 쓰기·구매·배포 작업은 병렬화하지 않는다.
- branch별 timeout과 실패 상태를 독립 기록한다.
- 완료 정책은 `all_required`; 실패 시 부분 결과와 누락 범위를 보존한다.
</parallel_safety>

<branch_output_contract>
agent: string
status: ready | needs_input | blocked
verified_facts: []
assumptions: []
deliverables: []
risks: []
open_questions: []
evidence_refs: []
skills_used: []
tools_used: []
</branch_output_contract>

<aggregation>
`project_orchestrator_agent`는 다음을 수행한다.
1. 단위·용어·버전을 정규화한다.
2. 중복을 합치되 provenance를 유지한다.
3. branch 간 충돌과 원인을 표시한다.
4. 근거 없는 다수 의견을 사실로 만들지 않는다.
5. 후속 의존 작업과 사람 승인 항목을 만든다.
</aggregation>

<output_contract>
status: ready | partial | blocked | needs_human_approval
pattern: parallel_fan_out_fan_in
parallel_capability: actual | simulated
branches: []
conflicts: []
merged_deliverables: []
follow_up_steps: []
approval_requests: []
trace_summary: []
termination_reason: string
</output_contract>

먼저 independence test, capability inventory, 실제·시뮬레이션 병렬 여부를 보여 준 뒤 실행하라.
````

## 전시 설계 입력 예

```text
위 Parallel Workflow로 같은 전시 brief를 공간, 콘텐츠, 인터랙션, AV 관점에서 독립 검토하고 총괄이 통합해줘.
각 분야 Skill을 확인하고 없으면 `$find-skills`로 찾아 후보만 제시해줘.
공유 파일은 수정하지 말고 최대 동시 Agent는 3개로 제한해줘.
```
