import asyncio
import unittest

from orchestration_lab import (
    Agent,
    AgentOutput,
    AgentSpec,
    BudgetExceeded,
    RunBudget,
    RunContext,
    WorkItem,
)
from orchestration_lab.patterns import parallel, sequential


def sleeping_agent(name: str, delay: float = 0.02) -> Agent:
    async def handler(item: WorkItem, context: RunContext) -> AgentOutput:
        await asyncio.sleep(delay)
        context.state[name] = item.instruction
        return AgentOutput(agent=name, content=f"{name} done")

    return Agent(AgentSpec(name=name, description=f"test agent {name}"), handler)


class CoreTests(unittest.IsolatedAsyncioTestCase):
    async def test_budget_is_shared_and_enforced(self) -> None:
        context = RunContext(budget=RunBudget(max_agent_calls=1))
        agent = sleeping_agent("worker", delay=0)
        await agent.run(WorkItem("one"), context)
        with self.assertRaises(BudgetExceeded):
            await agent.run(WorkItem("two"), context)

    async def test_sequential_trace_preserves_order(self) -> None:
        context = RunContext()
        agents = [sleeping_agent("first", 0), sleeping_agent("second", 0)]
        result = await sequential(agents, WorkItem("task"), context)
        self.assertEqual(result.metadata["order"], ["first", "second"])
        starts = [
            event.agent
            for event in context.event_log.events
            if event.kind == "agent_started"
        ]
        self.assertEqual(starts, ["first", "second"])

    async def test_parallel_starts_all_branches_before_finishing(self) -> None:
        context = RunContext(state={"seed": "kept"})
        agents = [sleeping_agent(f"worker_{index}") for index in range(3)]
        await parallel(agents, WorkItem("task"), context, max_concurrency=3)
        kinds = [event.kind for event in context.event_log.events]
        self.assertEqual(kinds[:3], ["agent_started"] * 3)
        self.assertNotIn("worker_0", context.state)
        self.assertEqual(context.state, {"seed": "kept"})


if __name__ == "__main__":
    unittest.main()
