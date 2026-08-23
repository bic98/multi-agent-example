from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
LINK_PATTERN = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
IGNORED_PARTS = {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache"}


def is_ignored(path: Path) -> bool:
    return any(part in IGNORED_PARTS for part in path.relative_to(ROOT).parts)


def local_link_errors() -> list[str]:
    errors: list[str] = []
    root_resolved = ROOT.resolve()
    for markdown in ROOT.rglob("*.md"):
        if is_ignored(markdown):
            continue
        text = markdown.read_text(encoding="utf-8")
        if text.count("```") % 2:
            errors.append(f"unbalanced code fence: {markdown.relative_to(ROOT)}")
        for raw_target in LINK_PATTERN.findall(text):
            target = raw_target.strip().split("#", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            target = unquote(target.strip("<>"))
            resolved = (markdown.parent / target).resolve()
            try:
                resolved.relative_to(root_resolved)
            except ValueError:
                errors.append(
                    f"link escapes repository: {markdown.relative_to(ROOT)} -> {raw_target}"
                )
                continue
            if not resolved.exists():
                errors.append(
                    f"missing local link: {markdown.relative_to(ROOT)} -> {raw_target}"
                )
    return errors


def json_errors() -> list[str]:
    errors: list[str] = []
    for path in ROOT.rglob("*.json"):
        if is_ignored(path):
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"invalid JSON: {path.relative_to(ROOT)}: {exc}")
    return errors


def required_file_errors() -> list[str]:
    required = [
        "README.md",
        "LICENSE",
        "멀티에이전트_오케스트레이션_최종통합본.md",
        "docs/SOURCES.md",
        "examples/README.md",
        "schemas/agent-result.schema.json",
    ]
    return [
        f"missing required file: {name}"
        for name in required
        if not (ROOT / name).is_file()
    ]


def distributed_guide_errors() -> list[str]:
    errors: list[str] = []
    root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for marker in (
        "## 1. AI Agent, Agentic AI, Multi-agent system",
        "## 4. 오케스트레이션 패턴 전체 지도",
        "## 7. 아이랩미디어 Agent roster",
    ):
        if marker not in root_readme:
            errors.append(f"root README is missing integrated guide section: {marker}")

    example_readmes = sorted((ROOT / "examples").glob("[0-9][0-9]_*/README.md"))
    if len(example_readmes) != 13:
        errors.append(f"expected 13 example guides, found {len(example_readmes)}")
    for readme in example_readmes:
        text = readme.read_text(encoding="utf-8")
        relative = readme.relative_to(ROOT)
        if len(text) < 1_500:
            errors.append(
                f"example guide is too short to be self-contained: {relative}"
            )
        for marker in ("```mermaid", "## 코드 연결", "## 실행", "최종 통합본"):
            if marker not in text:
                errors.append(f"example guide is missing {marker!r}: {relative}")
    return errors


def main() -> int:
    errors = [
        *required_file_errors(),
        *distributed_guide_errors(),
        *local_link_errors(),
        *json_errors(),
    ]
    if errors:
        print("Repository checks failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("Repository checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
