# Blackboard — 복사해서 실행하는 프롬프트

여러 Agent가 대화 원문 대신 version이 있는 공유 Artifact의 소유 key를 읽고 쓰도록 지시합니다.

````text
# Blackboard Workflow 실행

<goal>
{{USER_GOAL}}
</goal>

<architecture>
공유 Blackboard를 만든다.
참여 Agent:
- `experience_spatial_agent`
- `media_content_agent`
- `av_system_integration_agent`
- `rights_asset_protection_agent`

Agent마다 독립 Harness와 소유 key가 있다.
</architecture>

<capability_discovery>
1. 현재 shared artifact, file, database, versioning, locking Skill·Tool을 확인한다.
2. 실제 persistent shared state가 없으면 대화 안의 구조화 object로 시뮬레이션한다고 밝힌다.
3. gap이 있으면 `$find-skills`로 `shared artifact versioning`, `collaborative document workflow`, `state checkpoint`를 검색한다.
4. 후보와 권한을 제시하고 승인 없이 설치·외부 DB 연결하지 않는다.
</capability_discovery>

<blackboard_schema>
goal: string
verified_facts: []
hypotheses: []
decisions: []
open_tasks: []
artifacts: []
validation_results: []
version: integer
history: []
</blackboard_schema>

<ownership>
- spatial.* → `experience_spatial_agent`
- content.* → `media_content_agent`
- av.* → `av_system_integration_agent`
- rights.* → `rights_asset_protection_agent`
- validation.* → `integration_qa_agent`
다른 Agent 소유 key를 직접 overwrite하지 않고 change proposal을 남긴다.
</ownership>

<round_protocol>
1. Round 시작 시 모든 Agent에 같은 version snapshot을 준다.
2. 각 Agent는 자신의 key에 대한 patch와 evidence만 반환한다.
3. Runtime이 expected_version을 검사한다.
4. 충돌 없는 patch만 결정적 순서로 merge한다.
5. conflict는 overwrite하지 않고 conflict queue에 남긴다.
6. 새 변경이 없으면 converged로 종료한다.
</round_protocol>

<patch_contract>
agent: string
expected_version: integer
writes: {}
evidence_refs: []
reason: string
conflicts_seen: []
</patch_contract>

<limits>
max_rounds: {{MAX_ROUNDS|default:4}}
max_conflict_retries: 1
max_total_agent_calls: {{MAX_CALLS|default:16}}
</limits>

<safety>
- 전체 Artifact를 모든 모델 호출에 복사하지 않고 관련 slice만 제공한다.
- 사실, 가설, 결정, 생성물을 같은 필드에 섞지 않는다.
- 모든 write에 author, version, time, evidence를 남긴다.
- 외부 파일·DB write는 사용자 승인과 rollback 없이 실행하지 않는다.
</safety>

<output_contract>
status: converged | max_rounds | conflict | blocked | needs_human_approval
pattern: blackboard
final_version: integer
blackboard: {}
change_history: []
conflicts: []
open_tasks: []
skills_used: []
tools_used: []
termination_reason: string
</output_contract>

먼저 Blackboard schema, key ownership, 실제·시뮬레이션 state 여부, 필요한 Skill을 보여 준 뒤 시작하라.
````

## 사용자 요청 예

```text
위 Blackboard Workflow로 전시 제안의 공간, 콘텐츠, AV, 권리 산출물을 공동 작성해줘.
공유 Artifact·versioning Skill이 있는지 확인하고 없으면 `$find-skills`로 후보를 찾아줘.
각 Agent는 자기 key만 쓰고 conflict는 덮어쓰지 말아줘.
```
