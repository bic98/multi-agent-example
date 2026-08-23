from __future__ import annotations

import json
import sys

from .core import RunContext, WorkflowResult


def print_result(result: WorkflowResult, context: RunContext) -> None:
    payload = result.to_dict()
    payload["trace"] = [event.to_dict() for event in context.event_log.events]
    payload["budget"] = {
        "agent_calls": context.budget.agent_calls,
        "max_agent_calls": context.budget.max_agent_calls,
    }
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
