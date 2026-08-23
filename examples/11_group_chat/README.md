# 11. Group Chat

공유 transcript를 보며 한 번에 한 Agent만 발화합니다. 예제는 결정적 round-robin selector를 사용하고 모든 참가자가 한 번 말하면 종료합니다.

```bash
python examples/11_group_chat/main.py
```

LLM selector를 쓰더라도 허용 화자 목록, 연속 발화 제한, 최대 round, 명시적 종료 predicate를 코드로 검증하십시오.
