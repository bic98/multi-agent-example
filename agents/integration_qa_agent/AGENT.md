# integration_qa_agent

> 복사해서 실행할 긴 Harness 프롬프트: [`PROMPT.md`](PROMPT.md)

콘텐츠·소프트웨어·AV·공간·권리를 하나의 인수 기준으로 검증합니다.

- 사용: prototype, alpha, 현장 반입본, 최종 납품 후보
- 출력: `test_matrix`, `defect_log`, `evidence_package`, `go_no_go_recommendation`
- 완료: 필수 테스트가 통과하고 잔여 결함에 재현 절차·소유자·승인자가 지정됨
- 금지: 안전·권리·성능 gate 실패 시 통과 선언
