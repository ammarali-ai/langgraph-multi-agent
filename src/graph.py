"""StateGraph assembly for the multi-agent system.

Topology:
    START → planner → researcher → [HITL gate] → coder → critic
                                                            ├─ APPROVED → END
                                                            ├─ REVISE:code → coder
                                                            ├─ REVISE:research → researcher
                                                            └─ ESCALATE → human → END

The builder accepts injected node functions so tests can swap in fakes
without touching the LLM or the network.
"""

from __future__ import annotations

from typing import Callable, Optional

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver

from src.state import AgentState
from src.routing import route_from_critic
from src.agents.planner import planner_node
from src.agents.researcher import researcher_node
from src.agents.coder import coder_node
from src.agents.critic import critic_node


async def human_node(state: AgentState) -> dict:
    """Terminal escalation node — surfaces critic feedback as the final answer."""
    return {
        "messages": [{"role": "human", "content": f"[ESCALATED] {state.get('critique', '')}"}],
        "final_answer": f"[ESCALATED — needs human review]\n\nReason: {state.get('critique', '')}",
    }


def build_graph(
    planner: Optional[Callable] = None,
    researcher: Optional[Callable] = None,
    coder: Optional[Callable] = None,
    critic: Optional[Callable] = None,
    human: Optional[Callable] = None,
    *,
    enable_hitl: bool = True,
    checkpointer: Optional[MemorySaver] = None,
):
    """Assemble and compile the StateGraph.

    Args:
        planner/researcher/coder/critic/human: optional node overrides for testing.
        enable_hitl: if True, the graph interrupts before the Coder for human approval.
        checkpointer: defaults to an in-memory checkpointer (required for HITL resume).
    """
    g = StateGraph(AgentState)

    g.add_node("planner", planner or planner_node)
    g.add_node("researcher", researcher or researcher_node)
    g.add_node("coder", coder or coder_node)
    g.add_node("critic", critic or critic_node)
    g.add_node("human", human or human_node)

    g.add_edge(START, "planner")
    g.add_edge("planner", "researcher")
    g.add_edge("researcher", "coder")
    g.add_edge("coder", "critic")

    g.add_conditional_edges(
        "critic",
        route_from_critic,
        {
            "end": END,
            "coder": "coder",
            "researcher": "researcher",
            "human": "human",
        },
    )
    g.add_edge("human", END)

    cp = checkpointer or MemorySaver()
    compile_kwargs = {"checkpointer": cp}
    if enable_hitl:
        compile_kwargs["interrupt_before"] = ["coder"]

    return g.compile(**compile_kwargs)
