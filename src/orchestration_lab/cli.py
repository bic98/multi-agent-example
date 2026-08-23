from __future__ import annotations

import argparse
import asyncio

from .demo_suite import DEMOS, run_named
from .formatting import print_result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run an offline orchestration demo")
    parser.add_argument("pattern", choices=sorted(DEMOS))
    parser.add_argument(
        "--task", help="Override the default Korean exhibition-design task"
    )
    args = parser.parse_args()
    result, context = asyncio.run(run_named(args.pattern, args.task))
    print_result(result, context)


if __name__ == "__main__":
    main()
