import asyncio

from orchestration_lab.demo_suite import run_named
from orchestration_lab.formatting import print_result

if __name__ == "__main__":
    result, context = asyncio.run(run_named("review_refine"))
    print_result(result, context)
