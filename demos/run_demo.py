"""CLI demo — runs the graph end-to-end on one of three example tasks.

Usage:
    python demos/run_demo.py            # default: demo 1
    python demos/run_demo.py 2          # demo 2
    python demos/run_demo.py "your custom task here"
"""

from __future__ import annotations

import asyncio
import sys
from dotenv import load_dotenv

load_dotenv()

from src.graph import build_graph
from src.state import empty_state

DEMOS = {
    "1": "Find the 3 most cited papers on mixture-of-experts from 2024, summarize their key contributions, and write Python pseudocode for the top-k expert routing mechanism.",
    "2": "Write a Python script using stdlib only that computes the first 10 prime numbers and prints them.",
    "3": "Design a Redis-based rate limiter for a REST API. Write the implementation in Python (use a fakeredis-style dict if redis isn't installed) and explain potential race conditions.",
}


async def main() -> None:
    arg = sys.argv[1] if len(sys.argv) > 1 else "2"
    task = DEMOS.get(arg, arg)

    print("=" * 70)
    print(f"TASK: {task}")
    print("=" * 70)

    graph = build_graph(enable_hitl=False)
    config = {"configurable": {"thread_id": "cli-demo"}}

    async for chunk in graph.astream(empty_state(task), config=config, stream_mode="updates"):
        for node_name, delta in chunk.items():
            print(f"\n──▶ {node_name.upper()}")
            if "plan" in delta:
                for i, s in enumerate(delta["plan"]):
                    print(f"   {i+1}. {s}")
            if "research_findings" in delta:
                for f in delta["research_findings"][:3]:
                    print(f"   • {f.get('title','')[:80]}")
            if delta.get("code"):
                print(f"   code: {len(delta['code'])} chars")
            if delta.get("code_output"):
                print(f"   output: {delta['code_output'][:200]}")
            if delta.get("decision"):
                print(f"   decision: {delta['decision']}")
            if delta.get("final_answer"):
                print(f"\n{'='*70}\nFINAL ANSWER\n{'='*70}\n{delta['final_answer']}")


if __name__ == "__main__":
    asyncio.run(main())
