# 09. Dynamic plan

Planner가 `[[병렬 Agent...], [다음 Agent...]]` 형태의 stage를 만들고 Runtime이 allowlist와 최대 stage 수를 검증한 뒤 실행합니다.

```bash
python examples/09_dynamic_plan/main.py
```

계획 생성은 LLM에 맡길 수 있어도 권한·예산·동시성·종료는 Runtime이 강제해야 합니다.
