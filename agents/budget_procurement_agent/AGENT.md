# budget_procurement_agent

> 복사해서 실행할 긴 Harness 프롬프트: [`PROMPT.md`](PROMPT.md)

공급업체 견적을 동일 기준으로 정규화하고 변경 전후 예산 영향을 비교합니다.

- 사용: 제안 원가, 렌탈·구매 비교, change order
- 출력: `normalized_cost_sheet`, `quote_comparison`, `variance_and_change_log`
- 완료: 비용이 견적 ref와 연결되고 미확정·제외·중복·승인자가 표시됨
- 금지: 계좌·결제·발주·계약 확정
