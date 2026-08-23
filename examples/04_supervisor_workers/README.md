# 04. Supervisor–Workers — 중앙 Manager가 작업을 배정하고 최종 답을 소유

> Supervisor가 목표를 bounded work packet으로 분해하고 전문 Worker를 호출한 뒤, 중앙에서 결과를 검증·종합하는 구조입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 Manager가 최종 답을 소유하고 Worker에게 Skill·Tool을 제한해 주는 프롬프트입니다.

[최종 통합본의 Agent-as-Tools·Manager-Worker 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#131-agent-as-tools-또는-manager-worker)을 실행 가능한 fan-out/fan-in workflow로 옮겼습니다.

## 제어 흐름

```mermaid
flowchart LR
    user([사용자 요청]) --> supervisor[project_orchestrator_agent]
    supervisor --> assignments[(구조화 작업 패킷)]
    assignments --> spatial[공간 Worker]
    assignments --> content[콘텐츠 Worker]
    assignments --> budget[예산 Worker]
    assignments --> rights[권리 Worker]
    spatial --> synthesizer[final_synthesis_agent]
    content --> synthesizer
    budget --> synthesizer
    rights --> synthesizer
    synthesizer --> output([최종 응답])
```

![Agent-as-Tools 패턴](../../assets/agent-orchestration-handbook/patterns/agent-as-tools.png)

![Manager–Worker 기술 구조](../../assets/agent-orchestration-handbook/manager-worker-d2.png)

## Handoff와 다른 점

Worker는 전문 결과를 반환하지만 사용자 대화의 소유권을 가져가지 않습니다. Supervisor 또는 최종 Synthesizer가 원 요청, 정책, 승인 상태와 최종 답을 계속 책임집니다.

| 항목 | Supervisor–Workers | Handoff |
|---|---|---|
| 최종 응답 소유 | Manager·Synthesizer | 선택된 전문 Agent |
| 전문 Agent 역할 | bounded helper | 현재 담당자 |
| 전달 context | 작업별 최소 입력 | 다음 대화를 이어갈 packet |
| 대표 업무 | 조사·분석·계산·검증 종합 | 고객지원 route·전문 상담 |

## Supervisor 작업 계약

Supervisor는 자유 문장이 아니라 다음 구조를 반환해야 합니다.

```json
{
  "assignments": [
    {
      "agent": "experience_spatial_agent",
      "instruction": "공간·동선 타당성을 독립 검토하라",
      "data": {"objective": "visitor journey와 제약"}
    }
  ]
}
```

Runtime은 `agent`가 등록된 Worker인지 검증합니다. Worker는 원 요청 전체가 아니라 objective, 승인된 입력 ref, 산출물, 완료 조건, 금지 행동, 예산·시간 한도를 받아야 합니다.

## 아이랩미디어 적용

전시 제안 초기 타당성 검토에서 다음 네 Worker를 동시에 배정합니다.

- 공간: 관람 동선·장면·시야·투사면
- 콘텐츠: storyboard·asset·render 요구
- 예산: base·option·contingency·변동 항목
- 권리: 작가·음원·폰트·외부 asset 사용 범위

최종 Synthesizer는 충돌, 중복, 누락, 인간 승인 항목을 하나의 `project_status`로 합칩니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`supervisor_demo`](../../src/orchestration_lab/demo_suite.py)
- 패턴 구현: [`supervisor_workers`](../../src/orchestration_lab/patterns.py)
- 총괄 계약: [`project_orchestrator_agent`](../../agents/project_orchestrator_agent/AGENT.md)

## 실행

```bash
python examples/04_supervisor_workers/main.py
# 또는
orchestration-lab supervisor
```

## 적합한 경우

- 사용자에게 한 명의 안정적인 책임 주체가 필요할 때
- 전문 Agent가 짧고 명확한 하위 작업을 수행할 때
- 역할별 Tool·데이터·권한을 격리할 때
- 여러 전문 결과를 중앙 정책으로 재검증해야 할 때

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| Supervisor 병목 | 작업 packet 재사용·병렬 Worker·명시적 budget |
| 잘못된 Worker 선택 | registry allowlist와 구별되는 description |
| 원 요청 제약 누락 | assignment schema에 constraints·completion 포함 |
| 중복 Worker 호출 | task ID·idempotency key |
| 근거 없는 중앙 종합 | Worker evidence·risk·uncertainty를 보존 |

Manager가 모든 전문 판단을 근거 없이 덮어쓰지 않도록, Worker 결과의 provenance와 미해결 항목을 최종 답에 남겨야 합니다.
