# 08. Debate–Jury — 독립 제안, 교차 비평, 별도 판정

> 여러 Proposer가 서로의 첫 답을 보지 않고 후보를 만들고, Critic이 근거·누락·반론을 검토한 뒤 독립 Jury가 rubric으로 결론을 선택하는 구조입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 독립 Proposer, Critic, Jury와 Skill 탐색·판정 rubric을 정의합니다.

[최종 통합본의 Debate–Jury–Consensus 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#135-debate-jury-consensus)을 제안·비평·판정의 세 단계로 구현했습니다.

## 제어 흐름

```mermaid
flowchart LR
    problem([공통 문제]) --> safe[Risk-first Proposer]
    problem --> bold[Experience-first Proposer]
    problem --> cost[Cost-first Proposer]
    safe --> proposals[(독립 후보·근거)]
    bold --> proposals
    cost --> proposals
    proposals --> rightsCritic[권리 Critic]
    proposals --> budgetCritic[예산 Critic]
    rightsCritic --> jury[integration_qa Jury]
    budgetCritic --> jury
    proposals --> jury
    jury --> result([선택·점수·소수 의견])
```

![Debate–Jury 패턴](../../assets/agent-orchestration-handbook/patterns/debate-jury.png)

## 이 예제의 역할

### Proposers

- `content_proposer_safe`: risk-first
- `content_proposer_bold`: experience-first
- `content_proposer_budget`: cost-first

동일 기반 역할을 사용해도 실행 정체성, 관점, 상태가 분리되고 결과가 서로 비교·조정되므로 서로 다른 Agent로 작동할 수 있습니다.

### Critics

- `rights_critic`: 외부 자산·라이선스·배포 위험
- `budget_critic`: 비용 가정·변동·승인 누락

### Jury

- `jury_agent`: 후보와 비평을 함께 받아 명시적 선택과 점수 반환

## 다수결은 사실 검증이 아니다

여러 Agent가 같은 오류를 공유하면 합의가 오히려 오류를 강화할 수 있습니다. 따라서 다음을 분리해야 합니다.

```text
독립 후보 다양성
≠ 사실성
≠ deterministic validation
≠ 최종 인간 승인
```

Jury는 단순히 가장 많이 나온 주장을 고르지 않고 근거 품질, 요구 충족, 안전, 권리, 비용, 검증 가능성을 평가해야 합니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`debate_jury_demo`](../../src/orchestration_lab/demo_suite.py)
- 패턴 구현: [`debate_jury`](../../src/orchestration_lab/patterns.py)
- QA 판정 역할: [`integration_qa_agent`](../../agents/integration_qa_agent/AGENT.md)

패턴은 다음 순서를 코드로 고정합니다.

```python
proposals = await parallel(proposers, item, context)
critiques = await parallel(critics, item_with(proposals), context)
final = await judge.run(item_with(proposals, critiques), context)
```

## 실행

```bash
python examples/08_debate_jury/main.py
# 또는
orchestration-lab debate_jury
```

## 적합한 경우

- 후보 설계안·정책안·공급업체 비교
- 반론과 소수 의견이 중요한 위험 검토
- 서로 다른 모델·도구·전문성이 실제 다양성을 제공하는 경우
- 명시적인 Jury rubric과 검증 수단이 있는 경우

## 피해야 할 경우

- 다수결을 법률·안전·사실 판정으로 오해할 수 있는 고위험 결정
- 모든 Agent가 같은 Prompt·모델·근거를 사용해 오류가 강하게 상관될 때
- 단일 deterministic test로 바로 답할 수 있을 때

## 실패 위험과 안전장치

- 첫 후보는 서로 보지 못하게 하여 독립성 확보
- Critic과 Jury 역할·Prompt·권한 분리
- 근거 없는 주장의 반복 횟수를 점수로 사용하지 않음
- 소수 의견과 미해결 쟁점을 최종 결과에 남김
- 최대 토론 round·호출·비용 상한
- 최종 계약·구매·배포 결정은 사람 승인

Mixture-of-Agents가 계층별로 이전 답을 참고해 답을 개선하는 앙상블이라면, Debate–Jury는 반론·판정 protocol을 명시적으로 분리한다는 차이가 있습니다.
