# 02. Parallel fan-out / fan-in

공간·콘텐츠·인터랙션·AV처럼 서로의 중간 결과가 없어도 시작 가능한 검토를 동시에 실행하고 총괄 Agent가 모읍니다. 각 branch는 state 복사본을 사용합니다.

```bash
python examples/02_parallel/main.py
```

공유 파일·같은 DB row·결제 같은 부작용 작업은 이 형태로 병렬화하지 마십시오.
