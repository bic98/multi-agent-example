# 04. Supervisor–Workers

Supervisor가 전문 작업 패킷을 만들고, 독립 worker를 최대 3개씩 실행한 뒤 별도 synthesizer가 최종 결과를 소유합니다.

```bash
python examples/04_supervisor_workers/main.py
```

Supervisor 출력의 Agent 이름은 registry allowlist로 검증됩니다.
