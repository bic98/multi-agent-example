# 오케스트레이션 실행 예제 — 학습 지도

이 디렉터리는 [최종 통합본](../멀티에이전트_오케스트레이션_최종통합본.md)의 패턴 설명을 실행 가능한 코드와 자립형 README로 분할한 코드랩입니다.

> **공통 정의:** 멀티 에이전트 시스템은 구분 가능한 두 개 이상의 Agent가 공유 목표를 위해 명시적인 작업 분배·상태 전달·상호작용·종료 규칙으로 협업하는 시스템입니다.

모든 예제는 같은 전시 설계 요청과 같은 Agent roster를 사용합니다. 달라지는 것은 다음 네 가지입니다.

1. 누가 다음 Agent를 선택하는가?
2. 작업은 순차인가, 병렬인가?
3. 어떤 context와 state를 전달하는가?
4. 누가 최종 결과를 소유하며 언제 종료하는가?

각 폴더에는 두 가지 실행 경로가 있습니다.

- `PROMPT.md`: 코드 없이 Tool·Skill·Subagent가 있는 Harness에 붙여 넣는 긴 프롬프트
- `main.py`: 같은 제어 구조가 Runtime에서 어떻게 동작하는지 보여 주는 Python 예제

Skill이 부족하면 프롬프트가 `$find-skills`로 검색 후보를 제시하고 사용자 승인 전에는 설치하지 않도록 설계했습니다. 전체 사용법은 [프롬프트 설계 가이드](../PROMPTING_GUIDE.md)를 보십시오.

## 전체 예제

| 번호 | 패턴 | 한 문장 정의 | 핵심 안전장치 |
|---:|---|---|---|
| 00 | [Single-agent baseline](00_single_agent_baseline/README.md) | 한 Agent가 전체 목표를 처리하는 비교 기준선 | Multi-agent 대비 품질·비용·지연 측정 |
| 01 | [Sequential](01_sequential/README.md) | 앞 단계 출력을 다음 단계 입력으로 전달 | 고정 edge·단계별 계약·실패 gate |
| 02 | [Parallel fan-out/fan-in](02_parallel/README.md) | 독립 작업을 동시에 수행한 뒤 종합 | state 격리·동시성 상한·Aggregator |
| 03 | [Handoff](03_handoff/README.md) | 현재 Agent가 전문 Agent에 응답 소유권 이전 | 허용 대상·context policy·횟수 상한 |
| 04 | [Supervisor–Workers](04_supervisor_workers/README.md) | Manager가 bounded task를 배정하고 최종 답 소유 | worker allowlist·계약·예산 |
| 05 | [Hierarchical](05_hierarchical/README.md) | 팀별 Supervisor 결과를 root가 종합 | 깊이·팀/worker 동시성 제한 |
| 06 | [Review–Refine](06_review_refine/README.md) | 생성·평가·수정을 품질 기준까지 반복 | pass signal·deterministic validator·최대 반복 |
| 07 | [Blackboard](07_blackboard/README.md) | 대화 대신 버전이 있는 공용 Artifact로 협업 | snapshot 격리·merge·version history |
| 08 | [Debate–Jury](08_debate_jury/README.md) | 독립 제안·교차 비평·별도 Jury 판정 | 제안 독립성·rubric·최대 round |
| 09 | [Dynamic Plan](09_dynamic_plan/README.md) | Planner가 순차 stage와 병렬 worker를 동적으로 구성 | registry allowlist·stage/동시성 상한 |
| 10 | [Hybrid Stage-Gate](10_hybrid_stage_gate/README.md) | 병렬·순차·Review를 프로젝트 승인 gate로 결합 | 단계별 Artifact·사람 승인·선택적 회귀 |
| 11 | [Group Chat](11_group_chat/README.md) | 공유 transcript에서 한 번에 한 Agent가 발화 | 화자 검증·요약·round 상한 |
| 12 | [Magentic Ledger](12_magentic_ledger/README.md) | Manager가 Task·Progress Ledger로 선택·재계획 | round·stall·replan·호출 예산 |

## 공통 시나리오

```text
가족 관람객을 위한 20분 몰입형 미디어아트 전시를 설계하라.
```

예제마다 아이랩미디어 역할 중 필요한 Agent만 선택합니다.

- 총괄: `project_orchestrator_agent`
- 요구 구조화: `brief_proposal_agent`
- 공간: `experience_spatial_agent`
- 콘텐츠: `media_content_agent`
- 인터랙션: `interactive_ai_agent`
- AV: `av_system_integration_agent`
- 예산: `budget_procurement_agent`
- 권리: `rights_asset_protection_agent`
- 검수: `integration_qa_agent`
- 현장 운영: `installation_operations_agent`

각 Agent의 실제 계약과 예는 [`agents/`](../agents/README.md)에 있습니다.

## 실행

### 프롬프트로 실행

예제 폴더의 `PROMPT.md`를 현재 Harness에 붙여 넣고 마지막 사용자 입력 예를 자신의 업무로 바꿉니다.

```text
examples/10_hybrid_stage_gate/PROMPT.md의 계약으로 이 프로젝트를 설계해줘.
필요한 Skill과 Tool을 먼저 조사하고 없으면 `$find-skills`로 찾아 후보를 제시해줘.
외부 쓰기·구매·발송·배포는 승인 없이 하지 마.
```

### Python으로 실행

루트에서 설치합니다.

```bash
python -m pip install -e .
```

CLI:

```bash
orchestration-lab single
orchestration-lab parallel
orchestration-lab handoff
orchestration-lab review_refine
orchestration-lab magentic
```

파일 직접 실행:

```bash
python examples/01_sequential/main.py
python examples/10_hybrid_stage_gate/main.py
```

## 결과를 비교하는 방법

각 예제의 JSON 출력에서 다음 필드를 비교합니다.

| 필드 | 보는 이유 |
|---|---|
| `pattern` | 어떤 topology를 실행했는가? |
| `outputs` | 어떤 Agent가 어떤 중간 결과를 만들었는가? |
| `final.agent` | 누가 최종 결과를 소유하는가? |
| `metadata` | 순서·branch·path·round·종료 이유는 무엇인가? |
| `trace` | Agent 시작·완료·실패 순서가 설계와 일치하는가? |
| `budget` | 전체 workflow의 호출 수가 상한 안에 있는가? |

실제 모델을 연결할 때는 여기에 input/output token, latency, 비용, deterministic grader 점수, 여러 trial의 성공률을 추가하십시오.

## 추천 학습 순서

```text
Single baseline
  → Sequential
  → Parallel + Aggregator
  → Handoff / Supervisor 소유권 비교
  → Review-Refine
  → Blackboard / Group Chat 상태 공유 비교
  → Hierarchical / Dynamic Plan / Magentic
  → Hybrid Stage-Gate
```

단순한 일은 앞 단계에서 멈추는 것이 올바른 설계입니다. Agent 수를 늘리는 것이 학습 목표가 아니라, 업무 의존성과 책임에 맞는 가장 작은 구조를 선택하는 것이 목표입니다.
