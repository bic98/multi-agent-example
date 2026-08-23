# OpenAI Agents SDK client-side examples

공식 OpenAI 문서의 현재 소유권 구분을 작은 예제로 옮겼습니다.

- Handoff: 전문 Agent가 다음 사용자 응답의 소유권을 인수
- Agent-as-Tool: Manager가 전문 Agent를 bounded helper로 호출하고 최종 응답을 계속 소유
- 순차·병렬: 애플리케이션 코드가 실행 그래프와 동시성을 통제

버전은 2026-08-23 최신 릴리스인 `openai-agents==0.22.0`에 고정했습니다.

```bash
python -m pip install -e ".[openai]"
export OPENAI_API_KEY="..."
export OPENAI_MODEL="gpt-5.6-luna"
python frameworks/openai_agents_sdk/02_parallel.py
```

PowerShell에서는 `$env:OPENAI_API_KEY="..."` 형식을 사용합니다. API 호출에는 비용이 발생합니다. 이 폴더는 키가 없는 CI에서 문법 검사만 하며, 라이브 응답 품질을 통과로 간주하지 않습니다.

`05_hosted_multi_agent_beta.py`는 Responses API beta를 분리한 예입니다. 공식 문서에 따라 독립 workstream에만 사용하고 기본 동시성 3을 유지합니다.
