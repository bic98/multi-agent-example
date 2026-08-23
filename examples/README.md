# 실행 예제

모든 예제는 같은 전시 설계 요청과 같은 Agent 계약을 사용합니다. 차이는 **누가 다음 실행을 결정하고, 어떤 상태를 전달하며, 언제 종료하는가**입니다.

| 폴더 | 패턴 | 핵심 제어 | 반드시 둘 안전장치 |
|---|---|---|---|
| `00_single_agent_baseline` | 단일 Agent | 조정 없음 | 멀티 Agent 대비 기준선 |
| `01_sequential` | 순차 | 고정 코드 순서 | 단계별 계약·실패 gate |
| `02_parallel` | 병렬 fan-out/fan-in | 독립 branch 후 종합 | 상태 격리·동시성 상한 |
| `03_handoff` | Handoff | 현재 담당권 이전 | 허용 대상·전달 context 정책 |
| `04_supervisor_workers` | Manager–Worker | Manager가 배정·종합 | worker 계약·예산 |
| `05_hierarchical` | 계층형 | 팀별 supervisor 후 root 종합 | 깊이·팀 동시성 상한 |
| `06_review_refine` | Evaluator–Optimizer | 생성·검토·수정 | pass 기준·최대 반복 |
| `07_blackboard` | Shared Artifact | 버전 작업판에 읽기·쓰기 | snapshot 격리·merge 규칙 |
| `08_debate_jury` | Debate–Jury | 독립 제안·비평·판정 | 제안/판정 역할 분리 |
| `09_dynamic_plan` | 동적 그래프 | planner가 stage 생성 | Agent allowlist·stage 상한 |
| `10_hybrid_stage_gate` | 혼합 | 병렬→순차→검증→종합 | 단계별 gate·인간 승인 준비 |
| `11_group_chat` | Group Chat | 공유 transcript·화자 선택 | 화자 검증·round 상한 |
| `12_magentic_ledger` | Magentic형 | task/progress ledger·재계획 | stall·round·replan 상한 |

루트에서 설치한 뒤 실행합니다.

```bash
python -m pip install -e .
python examples/02_parallel/main.py
orchestration-lab review_refine
```

실행 결과는 최종 출력, 중간 Agent 출력, 전체 trace, 사용한 호출 예산을 JSON으로 표시합니다.
