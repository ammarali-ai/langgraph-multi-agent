"""Pure conditional routing functions for the LangGraph StateGraph.

Per CLAUDE.md: routers contain ZERO business logic, no LLM calls, no I/O.
They only inspect state and return a string key that the graph maps to a node.
"""

from __future__ import annotations

import os

from src.state import AgentState

MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "3"))


def route_from_critic(state: AgentState) -> str:
    """Decide where to go after the Critic.

    Returns one of: "end", "coder", "researcher", "human".
    The hard iteration cap fires regardless of the LLM's decision so we
    can never loop forever.
    """
    if state.get("iteration_count", 0) >= MAX_ITERATIONS:
        return "end"

    decision = state.get("decision", "")
    if decision == "APPROVED":
        return "end"
    if decision == "REVISE:code":
        return "coder"
    if decision == "REVISE:research":
        return "researcher"
    if decision == "ESCALATE":
        return "human"

    return "end"  # defensive fallback for malformed decisions
