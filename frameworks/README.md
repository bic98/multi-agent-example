# 최신 프레임워크 교차표

확인일: **2026-08-23**. 기본 예제는 특정 SDK 변화와 API 비용에서 분리하기 위해 `src/orchestration_lab`의 표준 라이브러리 구현을 사용합니다. 아래 버전과 공식 원본은 같은 패턴을 실제 프레임워크에 옮길 때의 기준입니다.

| 프레임워크 | 확인 버전 | 현재 권장 출발점 | 공식 원본 |
|---|---:|---|---|
| OpenAI Agents SDK | `openai-agents==0.22.0` | Handoff 또는 Agent-as-Tool의 소유권부터 결정 | [v0.22.0](https://github.com/openai/openai-agents-python/releases/tag/v0.22.0) · [오케스트레이션](https://developers.openai.com/api/docs/guides/agents/orchestration) |
| Microsoft Agent Framework | `1.0+` | stable orchestration 또는 graph workflow | [GitHub](https://github.com/microsoft/agent-framework) · [orchestrations](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/) |
| Google ADK Python | `google-adk==2.7.1` | ADK 2.0 `Workflow` graph | [v2.7.1](https://github.com/google/adk-python/releases/tag/v2.7.1) · [patterns](https://adk.dev/workflows/patterns/) |
| LangGraph | `langgraph==1.2.11` | `StateGraph`, 명시적 edge·reducer·checkpoint | [1.2.11](https://github.com/langchain-ai/langgraph/releases/tag/1.2.11) · [workflows](https://docs.langchain.com/oss/python/langgraph/workflows-agents) |
| CrewAI | `crewai==1.15.17` | 결정적 상태는 Flow, 팀 작업은 Crew process | [1.15.17](https://github.com/crewAIInc/crewAI/releases/tag/1.15.17) · [processes](https://docs.crewai.com/v1.15.17/en/concepts/processes) |
| AutoGen AgentChat | `0.7.5` | 기존 시스템 유지·연구 비교용 | [python-v0.7.5](https://github.com/microsoft/autogen/releases/tag/python-v0.7.5) · [teams](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html) |

주의할 현재 상태:

- 신규 Microsoft 프로젝트는 Agent Framework 1.0을 우선 검토합니다. AutoGen은 현재 maintenance mode입니다.
- Google ADK 2.0은 `SequentialAgent`·`ParallelAgent` 템플릿보다 graph `Workflow`를 우선합니다.
- `langgraph-supervisor-py`는 유지되지만, 해당 README도 새 사용례 대부분에 직접 tool 기반 supervisor를 권장합니다.
- CrewAI 공식 문서가 링크하는 `crewAI-examples` 저장소는 archived 상태이고 라이선스가 없으므로 코드를 복사하지 않았습니다.
- OpenAI Responses hosted Multi-agent는 GPT-5.6 계열 beta입니다. 안정적인 기본 학습 경로와 분리했습니다.

세부 링크와 연구 근거는 [`docs/SOURCES.md`](../docs/SOURCES.md)에 있습니다.
