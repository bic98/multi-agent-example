# 07. Blackboard

Agent들이 긴 대화를 복사하는 대신 버전이 있는 공용 산출물에 필요한 키만 씁니다. 각 round는 같은 snapshot을 읽고 Agent 순서로 merge합니다.

```bash
python examples/07_blackboard/main.py
```

프로덕션에서는 optimistic lock, 충돌 정책, append-only history, artifact checksum을 추가하십시오.
