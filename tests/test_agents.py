"""Unit tests for each agent node. All LLM calls are mocked — no API keys needed."""

from __future__ import annotations

import pytest

from src.state import empty_state, Finding
from src.agents.planner import planner_node, Plan
from src.agents.researcher import researcher_node, ResearchQuery
from src.agents.coder import coder_node, CodeArtifact
from src.agents.critic import critic_node, Critique


class FakeStructuredLLM:
    """Stand-in for `llm.with_structured_output(Model)` — returns a canned object."""
    def __init__(self, response):
        self._response = response

    async def ainvoke(self, _messages):
        return self._response


class FakeLLM:
    """Stand-in for ChatOpenAI. .with_structured_output(M) returns a FakeStructuredLLM."""
    def __init__(self, canned):
        self._canned = canned

    def with_structured_output(self, _model):
        return FakeStructuredLLM(self._canned)


# ---------- Planner ----------

@pytest.mark.asyncio
async def test_planner_returns_steps_and_resets_step_index():
    fake = FakeLLM(Plan(steps=["Research GRPO", "Write advantage function", "Test it"]))
    state = empty_state("Implement GRPO advantages")
    out = await planner_node(state, llm=fake)
    assert out["plan"] == ["Research GRPO", "Write advantage function", "Test it"]
    assert out["current_step"] == 0
    assert len(out["messages"]) == 1


# ---------- Researcher ----------

@pytest.mark.asyncio
async def test_researcher_uses_injected_search_and_accumulates_findings():
    fake = FakeLLM(ResearchQuery(query="GRPO advantage", rationale="needed"))
    fake_findings = [Finding(source="http://x", title="GRPO paper", snippet="...")]

    async def fake_search(_q, max_results=5):
        return fake_findings

    state = empty_state("Implement GRPO")
    state["plan"] = ["Research GRPO"]
    out = await researcher_node(state, llm=fake, search_fn=fake_search)
    assert out["research_findings"] == fake_findings
    assert "Found 1 results" in out["messages"][0]["content"]


# ---------- Coder ----------

@pytest.mark.asyncio
async def test_coder_executes_generated_code():
    fake = FakeLLM(CodeArtifact(code="print('hello from coder')", explanation="prints hello"))

    def fake_executor(code):
        return {"stdout": "hello from coder\n", "stderr": "", "returncode": 0}

    state = empty_state("say hello")
    state["plan"] = ["print hello"]
    out = await coder_node(state, llm=fake, executor=fake_executor)
    assert out["code"] == "print('hello from coder')"
    assert "hello from coder" in out["code_output"]


# ---------- Critic ----------

@pytest.mark.asyncio
async def test_critic_approves_and_sets_final_answer():
    fake = FakeLLM(Critique(decision="APPROVED", feedback="looks good", score=9))
    state = empty_state("say hello")
    state["code"] = "print('hi')"
    state["code_output"] = "hi\n"
    out = await critic_node(state, llm=fake)
    assert out["decision"] == "APPROVED"
    assert out["iteration_count"] == 1
    assert "Critic score: 9/10" in out["final_answer"]


@pytest.mark.asyncio
async def test_critic_revise_does_not_set_final_answer():
    fake = FakeLLM(Critique(decision="REVISE:code", feedback="off-by-one", score=5))
    state = empty_state("compute factorial")
    state["iteration_count"] = 1
    out = await critic_node(state, llm=fake)
    assert out["decision"] == "REVISE:code"
    assert out["iteration_count"] == 2
    assert out["final_answer"] == ""


# ---------- Code executor smoke test (real subprocess) ----------

def test_code_executor_runs_real_python():
    from src.tools.code_executor import run_python
    result = run_python("print(2 + 2)")
    assert result["returncode"] == 0
    assert "4" in result["stdout"]


def test_code_executor_captures_errors():
    from src.tools.code_executor import run_python
    result = run_python("raise ValueError('boom')")
    assert result["returncode"] != 0
    assert "ValueError" in result["stderr"]
