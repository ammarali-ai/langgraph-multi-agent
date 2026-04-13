"""Integration tests for the compiled StateGraph.

All agent nodes are mocked — these tests verify graph wiring, routing,
the iteration cap, and HITL interrupt behavior. No API keys required.
"""

from __future__ import annotations

import pytest

from src.graph import build_graph
from src.routing import route_from_critic, MAX_ITERATIONS
from src.state import empty_state


# ---------- Pure router unit tests ----------

def test_router_approved_routes_to_end():
    s = empty_state("t")
    s["decision"] = "APPROVED"
    s["iteration_count"] = 1
    assert route_from_critic(s) == "end"


def test_router_revise_code_routes_to_coder():
    s = empty_state("t")
    s["decision"] = "REVISE:code"
    s["iteration_count"] = 1
    assert route_from_critic(s) == "coder"


def test_router_revise_research_routes_to_researcher():
    s = empty_state("t")
    s["decision"] = "REVISE:research"
    s["iteration_count"] = 1
    assert route_from_critic(s) == "researcher"


def test_router_escalate_routes_to_human():
    s = empty_state("t")
    s["decision"] = "ESCALATE"
    assert route_from_critic(s) == "human"


def test_router_iteration_cap_overrides_decision():
    s = empty_state("t")
    s["decision"] = "REVISE:code"
    s["iteration_count"] = MAX_ITERATIONS
    assert route_from_critic(s) == "end"


def test_router_unknown_decision_falls_back_to_end():
    s = empty_state("t")
    s["decision"] = "garbage"
    assert route_from_critic(s) == "end"


# ---------- Full graph integration with mocked nodes ----------

def _fake_planner_factory():
    async def fn(state):
        return {"plan": ["step a", "step b"], "current_step": 0,
                "messages": [{"role": "planner", "content": "planned"}]}
    return fn


def _fake_researcher_factory():
    async def fn(state):
        return {"research_findings": [{"source": "x", "title": "t", "snippet": "s"}],
                "messages": [{"role": "researcher", "content": "searched"}]}
    return fn


def _fake_coder_factory():
    async def fn(state):
        return {"code": "print(1)", "code_output": "1\n",
                "messages": [{"role": "coder", "content": "coded"}]}
    return fn


def _fake_critic_factory(decisions):
    """Returns a critic that emits the given decisions in order."""
    state_box = {"i": 0}
    async def fn(state):
        d = decisions[min(state_box["i"], len(decisions) - 1)]
        state_box["i"] += 1
        out = {
            "decision": d,
            "critique": f"feedback {state_box['i']}",
            "iteration_count": state.get("iteration_count", 0) + 1,
            "messages": [{"role": "critic", "content": d}],
        }
        if d == "APPROVED":
            out["final_answer"] = "ok"
        return out
    return fn


@pytest.mark.asyncio
async def test_graph_happy_path_approved_first_try():
    g = build_graph(
        planner=_fake_planner_factory(),
        researcher=_fake_researcher_factory(),
        coder=_fake_coder_factory(),
        critic=_fake_critic_factory(["APPROVED"]),
        enable_hitl=False,
    )
    config = {"configurable": {"thread_id": "t1"}}
    final = await g.ainvoke(empty_state("hello"), config=config)
    assert final["decision"] == "APPROVED"
    assert final["iteration_count"] == 1
    assert final["final_answer"] == "ok"


@pytest.mark.asyncio
async def test_graph_revise_code_loops_then_approves():
    g = build_graph(
        planner=_fake_planner_factory(),
        researcher=_fake_researcher_factory(),
        coder=_fake_coder_factory(),
        critic=_fake_critic_factory(["REVISE:code", "APPROVED"]),
        enable_hitl=False,
    )
    config = {"configurable": {"thread_id": "t2"}}
    final = await g.ainvoke(empty_state("hello"), config=config)
    assert final["decision"] == "APPROVED"
    assert final["iteration_count"] == 2


@pytest.mark.asyncio
async def test_graph_iteration_cap_forces_termination():
    g = build_graph(
        planner=_fake_planner_factory(),
        researcher=_fake_researcher_factory(),
        coder=_fake_coder_factory(),
        critic=_fake_critic_factory(["REVISE:code"] * 10),
        enable_hitl=False,
    )
    config = {"configurable": {"thread_id": "t3"}}
    final = await g.ainvoke(empty_state("hello"), config=config)
    assert final["iteration_count"] == MAX_ITERATIONS
    assert final["decision"] == "REVISE:code"


@pytest.mark.asyncio
async def test_graph_escalation_routes_to_human_then_ends():
    g = build_graph(
        planner=_fake_planner_factory(),
        researcher=_fake_researcher_factory(),
        coder=_fake_coder_factory(),
        critic=_fake_critic_factory(["ESCALATE"]),
        enable_hitl=False,
    )
    config = {"configurable": {"thread_id": "t4"}}
    final = await g.ainvoke(empty_state("hello"), config=config)
    assert final["decision"] == "ESCALATE"
    assert "[ESCALATED" in final["final_answer"]


@pytest.mark.asyncio
async def test_graph_hitl_interrupts_before_coder():
    g = build_graph(
        planner=_fake_planner_factory(),
        researcher=_fake_researcher_factory(),
        coder=_fake_coder_factory(),
        critic=_fake_critic_factory(["APPROVED"]),
        enable_hitl=True,
    )
    config = {"configurable": {"thread_id": "t5"}}
    # First invoke — should pause before coder
    await g.ainvoke(empty_state("hello"), config=config)
    snapshot = g.get_state(config)
    assert "coder" in snapshot.next, f"expected interrupt before coder, got next={snapshot.next}"

    # Resume — should run coder + critic + end
    final = await g.ainvoke(None, config=config)
    assert final["decision"] == "APPROVED"
