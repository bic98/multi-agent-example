# Group Chat — 복사해서 실행하는 프롬프트

공유 대화에서 화자를 한 명씩 선택하고 최대 round와 종료 predicate를 강제하는 프롬프트입니다.

````text
# Group Chat Workflow 실행

<task>
{{SHARED_TASK}}
</task>

<participants>
- experience_spatial_agent
- media_content_agent
- av_system_integration_agent
- integration_qa_agent
</participants>

<capability_discovery>
1. 실제 Group Chat·shared transcript·speaker selector 기능이 있는지 확인한다.
2. 없으면 순차 역할 시뮬레이션이라고 표시한다.
3. 참가자별 Skill·Tool을 확인하고 gap이 있으면 `$find-skills`로 도메인 query를 검색한다.
4. 후보와 권한을 제시하고 승인 없이 설치하지 않는다.
</capability_discovery>

<speaker_policy>
- 한 round에 한 Agent만 발언한다.
- selector가 반환한 이름은 participant allowlist에 있어야 한다.
- 같은 Agent의 연속 발언은 최대 1회다.
- 첫 round는 공간 → 콘텐츠 → AV → QA round-robin을 사용한다.
- 이후 미해결 쟁점의 owner를 다음 화자로 선택한다.
</speaker_policy>

<shared_context>
각 화자에게 다음만 제공한다.
- 최근 2개 발언
- 오래된 대화 요약
- verified decisions
- open issues
- artifact refs
긴 Tool 결과·문서·JSON 원문은 Artifact ref로 대체한다.
</shared_context>

<message_contract>
speaker: string
claims: []
evidence_refs: []
agreements: []
disagreements: []
new_decisions: []
open_issues: []
requested_next_speaker: string | null
</message_contract>

<termination>
성공 조건:
- 모든 필수 요구가 결정 또는 open issue로 분류됨
- QA가 decision trace와 미해결 위험을 확인함
- 다음 화자 요청이 없음

상한:
- max_rounds: {{MAX_ROUNDS|default:8}}
- max_agent_calls: {{MAX_CALLS|default:8}}
- 반복 주장 2회 시 stall 종료
</termination>

<safety>
- 합의를 사실 검증으로 간주하지 않는다.
- 소수 의견과 evidence gap을 보존한다.
- 외부 행동은 대화 합의만으로 실행하지 않고 사람 승인을 받는다.
</safety>

<output_contract>
status: complete | max_rounds | stalled | needs_input | needs_human_approval
pattern: group_chat
execution_mode: actual | simulated
speaker_sequence: []
transcript_summary: []
decisions: []
minority_opinions: []
open_issues: []
artifact_refs: []
skills_used: []
tools_used: []
termination_reason: string
</output_contract>

먼저 실제 Group Chat 지원 여부, participant capability, speaker·termination 규칙을 보여 준 뒤 시작하라.
````

## 사용자 요청 예

```text
위 Group Chat Workflow로 전시 공간, 콘텐츠, AV, QA Agent가 같은 설계안을 검토하게 해줘.
각 Agent Skill이 없으면 `$find-skills`로 찾아 후보를 제시해줘.
최대 8 round, 같은 Agent 연속 발언 금지, 합의하지 못한 의견도 최종 결과에 남겨줘.
```
