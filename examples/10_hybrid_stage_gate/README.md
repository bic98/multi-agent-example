# 10. Hybrid Stage-Gate — 아이랩미디어 실무형 혼합 오케스트레이션

> 하나의 패턴을 모든 단계에 적용하지 않고, 독립성·의존성·품질·권한에 따라 Parallel, Sequential, Review–Refine, 중앙 종합, 사람 승인 Gate를 결합합니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 아이랩미디어형 전체 Stage-Gate와 `$find-skills` 기반 능력 탐색을 한 번에 제공합니다.

[최종 통합본의 아이랩미디어 업무별 오케스트레이션](../../멀티에이전트_오케스트레이션_최종통합본.md#107-아이랩미디어-업무별-권장-오케스트레이션)을 실행 가능한 대표 workflow로 옮겼습니다.

## 전체 흐름

```mermaid
flowchart LR
    request([프로젝트 요청]) --> feasibility[Stage 1<br/>병렬 타당성 검토]
    feasibility --> proposal[Stage 2<br/>순차 제안·예산]
    proposal --> quality[Stage 3<br/>Review-Refine QA]
    quality --> synthesis[Stage 4<br/>총괄 종합]
    synthesis --> human{사람 승인 Gate}
    human -->|승인| next([외부 발송·제작 준비])
    human -->|보완| owner[실패 소유 단계로 회귀]
    owner --> feasibility
    owner --> proposal
    owner --> quality
```

![아이랩미디어 Stage-Gate](../../assets/agent-orchestration-handbook/kitchen-ilabmedia-project-stage-gate.png)

## Stage 1. 독립 타당성 검토 — Parallel

같은 초기 요청으로 동시에 시작할 수 있는 세 영역을 격리된 state에서 실행합니다.

- `experience_spatial_agent`: 관람 동선·장면·공간 제약
- `av_system_integration_agent`: 장비·신호·서버·예비 경로
- `rights_asset_protection_agent`: 외부 자산·라이선스·배포 범위

각 branch는 parent state를 직접 수정하지 않고 결과 packet만 반환합니다.

## Stage 2. 제안 구조와 예산 — Sequential

타당성 검토 결과를 입력으로 다음 두 단계를 고정 순서로 실행합니다.

1. `brief_proposal_agent`: 요구사항·질문·범위 옵션 정리
2. `budget_procurement_agent`: BOM·범위·견적 조건을 예산 시나리오로 정규화

예산은 공간·장비·권리 범위에 의존하므로 Stage 1과 동시에 확정하지 않습니다.

## Stage 3. 콘텐츠 품질 Gate — Review–Refine

- Generator: `media_content_agent`
- Reviewer: `integration_qa_agent`
- 종료: `approved = true` 또는 최대 3회

권리·성능·fallback 요구가 부족하면 실패 항목만 콘텐츠 Agent로 되돌립니다.

## Stage 4. 중앙 종합

`project_orchestrator_agent`가 다음 세 결과를 받습니다.

- 타당성 검토 집계
- 제안·예산 결과
- QA를 통과했거나 한도에 도달한 콘텐츠 draft

총괄은 `project_status`, `decision_log`, 미해결 위험, 사람 승인 queue를 작성합니다.

## Agent roster와 프로젝트 단계

| 단계 | 주 Agent | 대표 산출물 |
|---|---|---|
| 문의·제안 | `brief_proposal_agent` | requirement matrix, 질문, scope option |
| 공간 경험 | `experience_spatial_agent` | visitor journey, zoning, scene-location matrix |
| 콘텐츠 | `media_content_agent` | storyboard, asset manifest, render·cue spec |
| 인터랙션 | `interactive_ai_agent` | state machine, sensor mapping, fallback |
| AV 통합 | `av_system_integration_agent` | BOM, signal flow, redundancy plan |
| 예산·조달 | `budget_procurement_agent` | normalized cost, quote comparison |
| 권리 | `rights_asset_protection_agent` | rights matrix, blocked assets, distribution log |
| 통합 검수 | `integration_qa_agent` | test matrix, defect log, go/no-go |
| 설치·운영 | `installation_operations_agent` | commissioning, runbook, rollback log |
| 전체 조정 | `project_orchestrator_agent` | work packets, decision log, approval queue |

각 역할의 상세 Prompt·manifest·입출력 예는 [`agents/`](../../agents/README.md)에 있습니다.

## 사람 승인·중단 조건

Agent가 작업을 완료했다는 사실만으로 다음 단계로 이동하지 않습니다.

| 행동 | 자동화 범위 | 사람 승인 조건 |
|---|---|---|
| 내부 조사·초안·비교 | 자동 실행 가능 | 허용된 자료와 read-only Tool 사용 |
| 가격·납기 제안 | 승인 가능한 draft만 | 근거 견적·유효기간·담당자 확인 |
| 외부 자산 사용 | 권리 matrix 작성까지 | 권리자·기간·지역·매체·변형 승인 |
| 구매·예약·계약 | 실행 금지 | 인간 승인과 별도 실행 권한 |
| 외부 발송·공개 | 실행 금지 | 사실·권리·비용 검수 통과 |
| 현장·운영 배포 | 실행 금지 | FAT/SAT·백업·rollback·maintenance window |

## 선택적 회귀

실패가 발생해도 전체 프로젝트를 처음부터 반복하지 않습니다.

- 권리 실패 → 권리·콘텐츠 단계
- 예산 변동 → 예산·범위 결정 단계
- FAT/SAT 실패 → 결함 소유 Agent와 QA
- 운영 장애 → AV·인터랙션·운영 Agent
- 고객 Change Request → 영향받는 work packet만 재실행

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 혼합 workflow: [`hybrid_stage_gate_demo`](../../src/orchestration_lab/demo_suite.py)
- 개별 패턴: [`patterns.py`](../../src/orchestration_lab/patterns.py)
- Project context: [`project-context.schema.json`](../../schemas/project-context.schema.json)

## 실행

```bash
python examples/10_hybrid_stage_gate/main.py
# 또는
orchestration-lab hybrid
```

출력의 `metadata.stages`, `quality_approved`, 전체 trace와 호출 예산을 확인하십시오. 실제 운영에서는 마지막 결과를 바로 발송하지 않고 `approval_packet`으로 변환해 인간 PM에게 전달해야 합니다.

## 핵심 교훈

- 패턴은 서로 경쟁하는 단일 선택지가 아니라 단계별로 조합할 수 있습니다.
- Parallel은 독립 타당성, Sequential은 의존성, Review는 품질, Handoff는 담당권에 사용합니다.
- 프로젝트 전진 조건은 Agent 발언이 아니라 승인된 Artifact와 Gate입니다.
- 권리·비용·안전·외부 행동은 인간 책임과 분리할 수 없습니다.
