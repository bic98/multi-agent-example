# Debate–Jury — 복사해서 실행하는 프롬프트

독립 후보, 교차 비평, 별도 Jury 판정을 분리하는 프롬프트입니다.

````text
# Debate–Jury Workflow 실행

<problem>
{{QUESTION_OR_DECISION}}
</problem>

<roles>
Proposers:
- `risk_first_proposer`
- `experience_first_proposer`
- `cost_first_proposer`

Critics:
- `rights_critic`
- `budget_critic`

Jury:
- `integration_qa_agent`
</roles>

<capability_discovery>
1. 현재 실제 독립 Subagent와 병렬 context를 지원하는지 확인한다.
2. 사실 검증, 출처 확인, rubric 평가 Skill·Tool을 조사한다.
3. gap이 있으면 `$find-skills`로 `multi agent debate evaluation`, `fact checking evidence`, `decision rubric`을 검색한다.
4. 후보와 권한을 제시하고 승인 없이 설치하지 않는다.
</capability_discovery>

<independence_protocol>
- Proposer의 첫 답은 다른 Proposer에게 공개하지 않는다.
- 각 Proposer는 claim, evidence, assumption, risk, proposal을 분리한다.
- 동일 Model을 사용하더라도 별도 Harness identity와 viewpoint를 유지한다.
- 실제 독립 context가 없으면 simulated debate라고 표시한다.
</independence_protocol>

<critic_protocol>
Critic은 후보를 인기나 문체가 아니라 다음 기준으로 검토한다.
- evidence quality
- requirement coverage
- contradiction
- rights·budget·safety risk
- falsifiability와 검증 가능성
소수 의견을 삭제하지 않는다.
</critic_protocol>

<jury_rubric>
{{JURY_CRITERIA|default:
- 요구 충족 30
- 근거 품질 25
- 실행 가능성 20
- 권리·안전 15
- 비용·운영 10}}
</jury_rubric>

<jury_policy>
- 단순 다수결을 사실 검증으로 사용하지 않는다.
- 후보별 점수와 근거를 공개한다.
- deterministic evidence check가 실패하면 consensus와 무관하게 보류한다.
- 합의 불가 시 unresolved와 사람 결정 항목을 반환한다.
</jury_policy>

<limits>
max_debate_rounds: {{MAX_ROUNDS|default:2}}
max_agent_calls: {{MAX_CALLS|default:10}}
stop_when: Jury가 충분한 근거로 하나를 선택하거나 합의 불가를 선언
</limits>

<output_contract>
status: selected | unresolved | blocked | needs_human_approval
pattern: debate_jury
independence: actual | simulated
proposals: []
critiques: []
jury_scores: []
selected_proposal: string | null
minority_opinions: []
evidence_gaps: []
approval_requests: []
skills_used: []
tools_used: []
termination_reason: string
</output_contract>

먼저 독립성 확보 방식, Jury rubric, 필요한 Skill gap을 보여 준 뒤 첫 후보를 생성하라.
````

## 사용자 요청 예

```text
위 Debate–Jury Workflow로 몰입형 전시 콘텐츠안 세 개를 위험 우선, 경험 우선, 비용 우선 관점에서 제안하고 판정해줘.
fact checking과 evaluation Skill을 확인하고 없으면 `$find-skills`로 찾아줘.
다수결만으로 선택하지 말고 근거와 소수 의견을 보존해줘.
```
