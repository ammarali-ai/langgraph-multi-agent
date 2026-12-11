"""Critic agent: evaluates the latest code+output and decides next action."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage

from src.llm import get_llm
from src.routing import MAX_ITERATIONS
from src.state import AgentState


Decision = Literal["APPROVED", "REVISE:code", "REVISE:research", "ESCALATE"]


class Critique(BaseModel):
    """Structured critic output. The router reads `decision` directly."""
    decision: Decision = Field(..., description="One of APPROVED, REVISE:code, REVISE:research, ESCALATE.")
    feedback: str = Field(..., description="Concrete, actionable feedback for the next agent.")
    score: int = Field(..., ge=1, le=10, description="Quality score 1-10.")


CRITIC_SYSTEM = """You are the Critic in a multi-agent system.
Evaluate the code and its execution output against the original task.

Decision rules:
- APPROVED: code is correct, runs cleanly, fully addresses the task (score >= 8).
- REVISE:code: code has bugs or is incomplete but the research is sufficient.
- REVISE:research: the underlying information is wrong/missing — need more research.
- ESCALATE: the task is ambiguous or impossible without human clarification.

Be strict but fair. Do NOT loop forever — if the answer is good enough, APPROVE."""


async def critic_node(state: AgentState, llm=None) -> dict:
    """Critic node. Returns updated decision, critique, and increments iteration_count."""
    llm = llm or get_llm()

    structured = llm.with_structured_output(Critique)
    crit: Critique = await structured.ainvoke([
        SystemMessage(content=CRITIC_SYSTEM),
        HumanMessage(content=(
            f"Task: {state['task']}\n\n"
            f"Code:\n{state.get('code', '(none)')}\n\n"
            f"Execution output:\n{state.get('code_output', '(none)')}\n\n"
            f"Iteration: {state.get('iteration_count', 0) + 1} of {MAX_ITERATIONS}"
        )),
    ])

    final_answer = ""
    if crit.decision == "APPROVED":
        final_answer = (
            f"Task: {state['task']}\n\n"
            f"Code:\n{state.get('code', '')}\n\n"
            f"Output:\n{state.get('code_output', '')}\n\n"
            f"Critic score: {crit.score}/10"
        )

    return {
        "critique": crit.feedback,
        "decision": crit.decision,
        "iteration_count": state.get("iteration_count", 0) + 1,
        "final_answer": final_answer,
        "messages": [{"role": "critic", "content": f"{crit.decision} (score {crit.score}): {crit.feedback}"}],
    }
