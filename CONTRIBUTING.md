# Contributing

1. 새 패턴은 먼저 단일 Agent 기준선과 실패 조건을 정의합니다.
2. 예제는 API 키 없이 결정적으로 테스트할 수 있어야 합니다.
3. 병렬 branch의 state·artifact 충돌 정책과 동시성 상한을 명시합니다.
4. 반복 흐름에는 success predicate와 round·시간·비용·stall 상한을 둡니다.
5. 최신 API를 언급하면 공식 문서·release tag·확인일을 `docs/SOURCES.md`에 추가합니다.
6. 외부 코드나 prompt를 복사하지 말고, 복사가 필요한 경우 원 라이선스와 고지를 유지합니다.

검증:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
python scripts/check_repo.py
```
