# Agent roster

이 디렉터리는 오케스트레이션 패턴과 역할 정의를 분리합니다. 각 Agent 폴더에는 다음 다섯 파일이 있습니다.

- `AGENT.md`: 역할, 경계, 완료 조건
- `PROMPT.md`: Tool·Skill·`$find-skills`·Handoff·출력 계약까지 포함한 복사형 긴 프롬프트
- `agent.json`: 오케스트레이터가 읽는 기계 판독 계약
- `adapter.py`: API 키 없이 실행되는 교육용 구현 연결부
- `example.json`: 대표 입력과 기대 결과

공통 입력은 [`project-context.schema.json`](../schemas/project-context.schema.json), 공통 출력은 [`agent-result.schema.json`](../schemas/agent-result.schema.json)을 따릅니다. 사용자는 `PROMPT.md`를 현재 Harness에 붙여 넣어 시작할 수 있습니다. 실제 서비스에서는 `adapter.py`를 모델·도구가 연결된 구현으로 교체하되, 프롬프트의 계약과 권한 경계는 유지하십시오.

프롬프트 설계 원리와 공통 Agent Builder 템플릿은 [`PROMPTING_GUIDE.md`](../PROMPTING_GUIDE.md)에 있습니다.

## 공통 원칙

1. 사실, 고객 발언, 내부 승인자료, 설계 제안, 가정을 분리합니다.
2. 중요한 주장에는 근거 ref와 확인일을 남깁니다.
3. 권리 상태가 불명확한 자산을 사용 가능으로 판정하지 않습니다.
4. 계약, 구매, 외부 발송, 운영 배포는 승인 없이 실행하지 않습니다.
5. 다음 Agent에는 목표·완료 작업·산출물 ref·미결 질문·제약만 전달합니다.
