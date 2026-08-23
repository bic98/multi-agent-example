import unittest

from orchestration_lab import RunContext, WorkItem
from orchestration_lab.demo_agents import build_roster
from orchestration_lab.demo_suite import DEMOS, run_named
from orchestration_lab.patterns import dynamic_plan, handoff, review_refine


class PatternTests(unittest.IsolatedAsyncioTestCase):
    async def test_every_offline_demo_completes(self) -> None:
        for name in DEMOS:
            with self.subTest(pattern=name):
                result, context = await run_named(name)
                self.assertTrue(result.final.content)
                self.assertGreater(context.budget.agent_calls, 0)
                self.assertLessEqual(
                    context.budget.agent_calls, context.budget.max_agent_calls
                )

    async def test_handoff_changes_owner_and_stops(self) -> None:
        roster = build_roster(delay=0)
        result = await handoff(
            roster,
            "project_orchestrator_agent",
            WorkItem("음원 저작권 범위를 검토하라", data={"routing": True}),
            RunContext(),
            max_handoffs=2,
        )
        self.assertEqual(
            result.metadata["path"],
            ["project_orchestrator_agent", "rights_asset_protection_agent"],
        )
        self.assertEqual(result.final.agent, "rights_asset_protection_agent")

    async def test_review_refine_has_explicit_pass_and_bound(self) -> None:
        roster = build_roster(delay=0)
        result = await review_refine(
            roster["media_content_agent"],
            roster["integration_qa_agent"],
            WorkItem("전시 콘텐츠 초안을 작성하라"),
            RunContext(),
            max_rounds=3,
        )
        self.assertTrue(result.metadata["approved"])
        self.assertEqual(result.metadata["rounds"], 2)

    async def test_dynamic_plan_rejects_unknown_agent(self) -> None:
        roster = build_roster(delay=0)

        async def bad_planner(item, context):
            from orchestration_lab import AgentOutput

            return AgentOutput(
                agent="project_orchestrator_agent",
                content="bad plan",
                data={"stages": [["not_registered"]]},
            )

        roster["project_orchestrator_agent"]._handler = bad_planner
        with self.assertRaises(KeyError):
            await dynamic_plan(
                roster["project_orchestrator_agent"],
                {"brief_proposal_agent": roster["brief_proposal_agent"]},
                WorkItem("task"),
                RunContext(),
            )


if __name__ == "__main__":
    unittest.main()
