# 03. Handoff

총괄이 요청을 분류한 뒤 전문 Agent에게 **현재 응답 소유권**을 넘깁니다. 전체 대화 대신 출발 목표·요약·구조화 데이터·경로만 전달합니다.

```bash
python examples/03_handoff/main.py
```

보조 결과만 필요하고 총괄이 최종 답을 소유해야 한다면 Handoff가 아니라 Manager–Worker를 사용하십시오.
