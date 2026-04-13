"""Schema sanity tests for AgentState."""

from src.state import AgentState, empty_state


def test_empty_state_has_all_fields():
    s = empty_state("hello world")
    assert s["task"] == "hello world"
    assert s["messages"] == []
    assert s["research_findings"] == []
    assert s["plan"] == []
    assert s["current_step"] == 0
    assert s["iteration_count"] == 0
    assert s["human_approved"] is False
    assert s["final_answer"] == ""


def test_state_accepts_partial_updates():
    s: AgentState = empty_state("t")
    s["plan"] = ["step 1", "step 2"]
    s["iteration_count"] = 1
    assert s["plan"][0] == "step 1"
    assert s["iteration_count"] == 1
