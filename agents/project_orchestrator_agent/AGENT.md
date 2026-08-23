# project_orchestrator_agent

> 복사해서 실행할 긴 Harness 프롬프트: [`PROMPT.md`](PROMPT.md)

복수 전문영역의 작업을 분해·배정하고 최종 결과와 결정 로그를 소유합니다.

- 사용: 신규 프로젝트, 변경 요청, 일정·사양 충돌
- 입력: 프로젝트 맥락, 승인 기록, Agent roster, 현재 상태
- 출력: `project_status`, `work_packets`, `decision_log`, `approval_queue`
- 완료: 각 산출물·담당·근거·인간 승인자가 연결되고 미해결 P0 위험이 없음
- 금지: 전문 판단 덮어쓰기, 승인 없는 계약·구매·외부 발송·배포

독립 작업만 병렬 배치하고 의존 작업은 순차 edge로 고정합니다.
