# 07. Blackboard — 대화보다 버전이 있는 공유 Artifact

> Agent들이 전체 대화를 서로 복사하지 않고, 공용 작업판의 사실·계획·산출물·검증 상태를 읽고 쓰는 협업 구조입니다.

**코드 없이 사용:** [`PROMPT.md`](PROMPT.md)는 Blackboard schema, key ownership, version·merge 규칙을 선언합니다.

[최종 통합본의 Blackboard 설명](../../멀티에이전트_오케스트레이션_최종통합본.md#134-blackboard-또는-shared-artifact-architecture)을 snapshot 격리와 version history가 있는 실행 예제로 옮겼습니다.

## 제어 흐름

```mermaid
flowchart TD
    request([공통 목표]) --> board[(Blackboard vN)]
    board --> snapshot[동일 snapshot 배포]
    snapshot --> spatial[공간 Agent]
    snapshot --> content[콘텐츠 Agent]
    snapshot --> av[AV Agent]
    snapshot --> rights[권리 Agent]
    spatial --> merge[결정적 merge]
    content --> merge
    av --> merge
    rights --> merge
    merge --> board
    board --> changed{"새 변경이 있는가?"}
    changed -->|예| snapshot
    changed -->|아니오| output([수렴된 Artifact])
```

![Blackboard 패턴](../../assets/agent-orchestration-handbook/patterns/blackboard.png)

![Blackboard 기술 구조](../../assets/agent-orchestration-handbook/blackboard-d2.png)

## Group Chat과 다른 점

| 항목 | Blackboard | Group Chat |
|---|---|---|
| 공유 중심 | 구조화 Artifact·상태 | 대화 transcript |
| 적합한 작업 | 문서·코드·설계 상태 공동 갱신 | 토론·설명·협상 |
| 충돌 문제 | 같은 key·version 동시 쓰기 | 반복 발언·context 팽창 |
| 재시작 | version·history로 용이 | 대화 요약·session 복원이 필요 |

## 이 예제의 Blackboard

초기 상태:

```json
{
  "version": 0,
  "values": {
    "goal": "가족 관람객을 위한 20분 몰입형 미디어아트 전시"
  }
}
```

각 Agent는 같은 snapshot을 읽고 자신이 소유한 key에 대한 `writes`를 반환합니다.

```json
{
  "writes": {
    "artifact.media_content_agent": "storyboard@v1"
  }
}
```

Runtime은 Agent 순서로 변경을 merge하고 실제 값이 달라질 때만 board version을 올립니다. 다음 round에서 새 변경이 없으면 `converged`로 종료합니다.

## 권장 실무 스키마

```yaml
goal: string
verified_facts: []
hypotheses: []
decisions: []
open_tasks: []
artifacts: []
validation_results: []
version: integer
```

사실, 가설, 결정, 생성물을 같은 필드에 섞지 않는 것이 핵심입니다.

## 코드 연결

- 실행 파일: [`main.py`](main.py)
- 예제 구성: [`blackboard_demo`](../../src/orchestration_lab/demo_suite.py)
- 상태 모델: [`Blackboard`](../../src/orchestration_lab/patterns.py)
- 반복 실행: [`blackboard`](../../src/orchestration_lab/patterns.py)

## 실행

```bash
python examples/07_blackboard/main.py
# 또는
orchestration-lab blackboard
```

출력에서 `final.data.blackboard`, `history`, `metadata.version`, `metadata.stop`을 확인하십시오.

## 적합한 경우

- 문서·코드·설계안처럼 장기적으로 공동 갱신되는 산출물
- 전체 transcript 대신 관련 상태 조각만 공유해야 하는 작업
- checkpoint·resume·감사 기록이 필요한 workflow
- 역할별로 소유하는 key와 Artifact가 분명한 경우

## 실패 위험과 안전장치

| 위험 | 안전장치 |
|---|---|
| 동시에 같은 key 수정 | optimistic lock·expected version·작업 lease |
| 오래된 snapshot 덮어쓰기 | compare-and-swap·conflict result |
| 공유 메모리 오염 | 사실·가설·결정 분리와 TTL·요약 |
| 전체 Artifact 전달 비용 | 관련 slice·artifact ref·checksum만 전달 |
| 끝나지 않는 갱신 | convergence predicate와 `max_rounds` |

프로덕션에서는 append-only event log, 작성 Agent, 근거, 시간, idempotency key, artifact checksum을 함께 저장하십시오.
