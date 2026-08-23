import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {
    "name",
    "description",
    "when_to_use",
    "inputs",
    "outputs",
    "handoff_to",
    "side_effect_policy",
    "completion_criteria",
    "max_attempts",
}


class AgentContractTests(unittest.TestCase):
    def test_each_agent_folder_has_contract_code_and_example(self) -> None:
        names: set[str] = set()
        folders = [path for path in (ROOT / "agents").iterdir() if path.is_dir()]
        self.assertEqual(len(folders), 10)
        for folder in folders:
            with self.subTest(agent=folder.name):
                for filename in (
                    "AGENT.md",
                    "PROMPT.md",
                    "agent.json",
                    "adapter.py",
                    "example.json",
                ):
                    self.assertTrue((folder / filename).is_file(), filename)
                manifest = json.loads(
                    (folder / "agent.json").read_text(encoding="utf-8")
                )
                self.assertTrue(REQUIRED.issubset(manifest))
                self.assertEqual(manifest["name"], folder.name)
                self.assertRegex(manifest["name"], re.compile(r"^[a-z][a-z0-9_]*$"))
                self.assertNotIn(manifest["name"], names)
                names.add(manifest["name"])
                example = json.loads(
                    (folder / "example.json").read_text(encoding="utf-8")
                )
                self.assertIn("input", example)
                self.assertIn("expected", example)
                prompt = (folder / "PROMPT.md").read_text(encoding="utf-8")
                self.assertIn("Agent = Model + Agent Harness", prompt)
                self.assertIn("$find-skills", prompt)
                self.assertIn("<capability_discovery>", prompt)
                self.assertIn("<output_contract>", prompt)

    def test_handoff_targets_exist(self) -> None:
        manifests = {
            path.parent.name: json.loads(path.read_text(encoding="utf-8"))
            for path in (ROOT / "agents").glob("*/agent.json")
        }
        for name, manifest in manifests.items():
            with self.subTest(agent=name):
                self.assertTrue(set(manifest["handoff_to"]).issubset(manifests))


if __name__ == "__main__":
    unittest.main()
