# Sources and verification notes

마지막 확인: **2026-08-23 (Asia/Seoul)**

이 저장소는 공식 제품 문서·원본 GitHub·논문 출판 페이지를 우선해 설계했습니다. 코드 구조와 설명은 새로 작성했으며, 링크된 저장소의 예제 코드를 복사하지 않았습니다. 숫자 결과는 해당 논문의 모델·과제·예산 조건 안에서만 해석해야 합니다.

## 0. Skill 탐색

- [skills.sh](https://skills.sh/): 공개 Agent Skill catalog
- Skills CLI: `npx skills find <query>`, `npx skills add <package>`, `npx skills check`, `npx skills update`
- 이 저장소의 프롬프트는 필요한 능력이 현재 Harness에 없을 때 `$find-skills`로 후보를 탐색하도록 지시합니다. 검색과 설치를 분리하며, 설치·외부 연결은 사용자 승인 전에 실행하지 않습니다.

## 1. 최신 프레임워크와 공식 예제

### OpenAI

- [Agents SDK v0.22.0](https://github.com/openai/openai-agents-python/releases/tag/v0.22.0), 2026-08-19, MIT
- [Orchestration and handoffs](https://developers.openai.com/api/docs/guides/agents/orchestration): Handoff는 전문 Agent가 소유권을 인수하고, Agent-as-Tool은 Manager가 최종 답을 소유
- [Results and state](https://developers.openai.com/api/docs/guides/agents/results): `final_output`, `to_input_list()`, `last_agent`, resumable state
- [Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals): model·tool·guardrail·handoff 전체 trace와 반복 eval
- [Responses Multi-agent beta](https://developers.openai.com/api/docs/guides/responses-multi-agent): GPT-5.6 계열 beta, 독립 bounded workstream에 적합, 기본 권장 동시성 3
- 원본 SDK 예제: [deterministic](https://github.com/openai/openai-agents-python/blob/v0.22.0/examples/agent_patterns/deterministic.py), [parallelization](https://github.com/openai/openai-agents-python/blob/v0.22.0/examples/agent_patterns/parallelization.py), [agents as tools](https://github.com/openai/openai-agents-python/blob/v0.22.0/examples/agent_patterns/agents_as_tools.py), [routing](https://github.com/openai/openai-agents-python/blob/v0.22.0/examples/agent_patterns/routing.py)

### Microsoft

- [Microsoft Agent Framework 1.0 GA](https://devblogs.microsoft.com/agent-framework/microsoft-agent-framework-version-1-0/), 2026-04-03
- [Orchestration patterns reach 1.0](https://devblogs.microsoft.com/agent-framework/agent-frameworks-orchestration-patterns-reach-1-0/), 2026-07-08: Sequential, Concurrent, Group Chat, Handoff, Magentic stable
- [Workflow orchestrations](https://learn.microsoft.com/en-us/agent-framework/workflows/orchestrations/)와 [GitHub](https://github.com/microsoft/agent-framework)
- [AutoGen](https://github.com/microsoft/autogen): 현재 maintenance mode. 역사적·기존 시스템 비교 자료로만 분류
- [Magentic-One](https://www.microsoft.com/en-us/research/publication/magentic-one-a-generalist-multi-agent-system-for-solving-complex-tasks/): 계획·progress ledger·재계획을 가진 manager 구조
- [Magentic-UI](https://www.microsoft.com/en-us/research/publication/magentic-ui-report/): co-planning, action guard, 인간 승인과 최종 검증

### Google ADK

- [ADK Python v2.7.1](https://github.com/google/adk-python/releases/tag/v2.7.1), 2026-08-17, Apache-2.0
- [Why we built ADK 2.0](https://developers.googleblog.com/en/why-we-built-adk-20/): 결정적 순서·라우팅·오류 처리는 graph/code, 모호한 판단만 LLM에 맡기는 방향
- [Workflow patterns](https://adk.dev/workflows/patterns/)와 [Graph routes](https://adk.dev/workflows/graph-routes/)
- 원본 2.x 예제: [sequence](https://github.com/google/adk-python/tree/v2.7.1/contributing/samples/workflows/sequence), [fan-out/fan-in](https://github.com/google/adk-python/tree/v2.7.1/contributing/samples/workflows/fan_out_fan_in), [route](https://github.com/google/adk-python/tree/v2.7.1/contributing/samples/workflows/route), [loop](https://github.com/google/adk-python/tree/v2.7.1/contributing/samples/workflows/loop)
- 구 `SequentialAgent`·`ParallelAgent`·`LoopAgent` 템플릿은 호환 방식이며 ADK 2.0 Python/Go에서는 graph workflow가 우선

### LangGraph

- [LangGraph 1.2.11](https://github.com/langchain-ai/langgraph/releases/tag/1.2.11), 2026-08-11, MIT
- [Workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents): prompt chain, parallel, router, orchestrator–worker, evaluator–optimizer
- [Multi-agent overview](https://docs.langchain.com/oss/python/langchain/multi-agent)와 [Handoffs](https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs)
- [langgraph-supervisor-py](https://github.com/langchain-ai/langgraph-supervisor-py): 유지 중이지만 README는 새 사용례 대부분에 직접 tool 기반 supervisor를 권장

### CrewAI

- [CrewAI 1.15.17](https://github.com/crewAIInc/crewAI/releases/tag/1.15.17), 2026-08-20, MIT
- [Processes 1.15.17](https://docs.crewai.com/v1.15.17/en/concepts/processes): Sequential과 Hierarchical
- [Flows](https://docs.crewai.com/v1.15.17/en/concepts/flows): 결정적 routing과 상태
- [Tasks](https://docs.crewai.com/v1.15.17/en/concepts/tasks): `async_execution`, `context`, structured output·guardrail
- `crewAI-examples`는 2026-04-20 archived이고 라이선스가 없어 코드 원본으로 사용하지 않음

### AutoGen

- [AutoGen AgentChat 0.7.5](https://github.com/microsoft/autogen/releases/tag/python-v0.7.5), 2025-09-30
- [Teams](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/tutorial/teams.html), [GraphFlow](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/graph-flow.html), [SelectorGroupChat](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/selector-group-chat.html), [Swarm](https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/swarm.html)
- GraphFlow는 experimental이며, Swarm의 Handoff·stateful tool은 병렬 tool call과 함께 쓸 때 별도 주의가 필요

## 2. 최신 연구와 동료평가 자료

| 시점·상태 | 연구 | 이 저장소에 반영한 점 |
|---|---|---|
| 2026-07·arXiv preprint | [Scaling LLM-Driven Multi-Agent Systems](https://arxiv.org/abs/2607.27942) | 단순성, 선택적 loop, 요약 통신, 중간 복잡도부터 평가 |
| 2026-07·ACL | [TraceElephant](https://aclanthology.org/2026.acl-long.912/) | 최종 답뿐 아니라 전체 실행 trace와 환경 상태를 보존 |
| 2026-07·ACL Demo | [PROTEA](https://aclanthology.org/2026.acl-demo.3/) | node별 산출물·역방향 평가·before/after 회귀검사 |
| 2026-05·arXiv preprint | [Differentiable Mixture-of-Agents](https://arxiv.org/abs/2605.15706) | 단계별 문맥 기반 희소 routing은 고급 연구로 분리 |
| 2026-02·arXiv preprint | [Understanding Multi-Agent LLM Frameworks](https://arxiv.org/abs/2602.03128) | 프레임워크 선택만으로 latency·accuracy가 달라지므로 같은 과제로 비교 |
| 2025-12·arXiv preprint | [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296) | 병렬화 가능성·오류 증폭·조정 overhead를 측정하고 단일 Agent 기준선을 유지 |
| 2025·NeurIPS D&B | [Why Do Multi-Agent LLM Systems Fail? (MAST)](https://papers.nips.cc/paper_files/paper/2025/hash/b1041e52d3be19f0a9bc491657488e4a-Abstract-Datasets_and_Benchmarks_Track.html) | system design, inter-agent misalignment, verification·termination 실패를 테스트 대상으로 포함 |
| 2025-07·ACL | [MultiAgentBench](https://aclanthology.org/2025.acl-long.421/) | topology와 milestone 기반 협업 평가 |
| 2025-11·EMNLP Demo | [MALLM](https://aclanthology.org/2025.emnlp-demos.29/) | debate persona·discussion·decision protocol을 분리 |
| 2025·ICLR Oral | [AFlow](https://openreview.net/forum?id=z5uVAKwmjf) | workflow search는 반복 과제의 고급 최적화로 분리 |
| 2024·ICLR | [MetaGPT](https://proceedings.iclr.cc/paper_files/paper/2024/file/6507b115562bb0a305f1958ccc87355a-Paper-Conference.pdf) | 역할 전문화보다 SOP와 구조화 산출물 계약을 강조 |
| 2023·NeurIPS | [Reflexion](https://papers.nips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html) · [Self-Refine](https://papers.nips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html) | feedback memory·generate/evaluate/refine에 명시적 반복 상한 추가 |

## 3. 프로덕션 사례와 평가 지침

- [Anthropic, Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 2024-12-19: chaining, routing, parallelization, orchestrator–workers, evaluator–optimizer
- [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), 2025-06-13: lead orchestrator와 병렬 subagent, 높은 token 비용과 shared-context 작업의 한계
- [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), 2026-01-09: task, trial, grader, trace, outcome, harness와 다중 grader
- [Anthropic, Building a C compiler with parallel Claudes](https://www.anthropic.com/engineering/building-c-compiler), 2026-02-05: 독립 clone·task lock·test oracle의 효과와 단일 병목에서의 실패 사례

## 4. 해석 원칙

1. 멀티에이전트는 기본값이 아닙니다. 단일 Agent 기준선을 먼저 측정합니다.
2. 순차 의존성·공유 가변 상태·단일 외부 병목이면 결정적 단일/순차 흐름을 우선합니다.
3. 독립 workstream·전문화·context 격리·독립 검증이 측정 가능한 이득을 줄 때만 병렬 Agent를 추가합니다.
4. 모든 반복은 성공 predicate와 round·시간·호출·비용·stall 상한을 함께 가집니다.
5. 최종 outcome과 process trace를 모두 평가하고, 같은 과제를 여러 trial로 실행합니다.
