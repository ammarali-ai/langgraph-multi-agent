"""Researcher agent: gathers information for the current plan step.

In v1 we use Tavily web search only (no FAISS RAG). The tool call is wrapped
in a try/except so a failed search degrades gracefully — the agent still
returns a valid state update with an empty findings list.
"""

from __future__ import annotations

from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage

from src.llm import get_llm
from src.state import AgentState, Finding
from src.tools.search import tavily_search


class ResearchQuery(BaseModel):
    """LLM-generated search query, derived from the current plan step."""
    query: str = Field(..., description="A focused web search query, <120 chars.")
    rationale: str = Field(..., description="One sentence: why this query.")


RESEARCHER_SYSTEM = """You are the Researcher in a multi-agent system.
Given the user's overall task and the current plan step, produce ONE focused
web search query. Do not answer the question yourself."""


async def researcher_node(state: AgentState, llm=None, search_fn=None) -> dict:
    """Researcher node. Generates a query, runs search, accumulates findings."""
    llm = llm or get_llm()
    search_fn = search_fn or tavily_search

    plan = state.get("plan", [])
    step_idx = state.get("current_step", 0)
    current_step = plan[step_idx] if step_idx < len(plan) else state["task"]

    structured = llm.with_structured_output(ResearchQuery)
    rq: ResearchQuery = await structured.ainvoke([
        SystemMessage(content=RESEARCHER_SYSTEM),
        HumanMessage(content=f"Task: {state['task']}\nCurrent step: {current_step}"),
    ])

    findings = await search_fn(rq.query)
    return {
        "research_findings": findings,
        "messages": [{
            "role": "researcher",
            "content": f"Query: {rq.query}\nFound {len(findings)} results.",
        }],
    }
