"""Planner agent: decomposes a user task into an ordered list of subtasks."""

from __future__ import annotations

from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage

from src.llm import get_llm
from src.state import AgentState


class Plan(BaseModel):
    """Structured planner output. Used by the router and Researcher."""
    steps: list[str] = Field(
        ...,
        description="Ordered list of concrete subtasks. Each step should be actionable.",
        min_length=1,
        max_length=8,
    )


PLANNER_SYSTEM = """You are the Planner in a multi-agent system.
Decompose the user's task into 2-6 concrete, ordered subtasks.
Each step must be actionable by either a Researcher (web search) or a Coder (Python).
Do NOT solve the task. Do NOT add commentary. Output only the structured plan."""


async def planner_node(state: AgentState, llm=None) -> dict:
    """Planner node. Returns a partial state update with `plan` and `current_step`."""
    llm = llm or get_llm()
    structured = llm.with_structured_output(Plan)
    plan: Plan = await structured.ainvoke([
        SystemMessage(content=PLANNER_SYSTEM),
        HumanMessage(content=f"Task: {state['task']}"),
    ])
    return {
        "plan": plan.steps,
        "current_step": 0,
        "messages": [{"role": "planner", "content": "\n".join(f"{i+1}. {s}" for i, s in enumerate(plan.steps))}],
    }
