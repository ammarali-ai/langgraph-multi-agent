"""Shared AgentState for the LangGraph multi-agent system.

LangGraph requires state to be a TypedDict (not a dataclass) so it can merge
partial updates returned by nodes. Fields annotated with `operator.add` are
*accumulating* (every node's return value is appended); all other fields are
last-write-wins.
"""

from __future__ import annotations

import operator
from typing import Annotated, Any, TypedDict


class Finding(TypedDict):
    """A single piece of evidence gathered by the Researcher."""
    source: str   # URL or doc id
    title: str
    snippet: str


class AgentState(TypedDict, total=False):
    # ---- Immutable input ----
    task: str

    # ---- Accumulating fields (merged via operator.add) ----
    messages: Annotated[list[dict[str, Any]], operator.add]
    research_findings: Annotated[list[Finding], operator.add]

    # ---- Overwriting fields (last write wins) ----
    plan: list[str]
    current_step: int
    code: str
    code_output: str
    critique: str
    decision: str            # APPROVED | REVISE:research | REVISE:code | ESCALATE
    iteration_count: int
    human_approved: bool
    final_answer: str


def empty_state(task: str) -> AgentState:
    """Factory for a fresh AgentState at graph entry."""
    return AgentState(
        task=task,
        messages=[],
        research_findings=[],
        plan=[],
        current_step=0,
        code="",
        code_output="",
        critique="",
        decision="",
        iteration_count=0,
        human_approved=False,
        final_answer="",
    )
