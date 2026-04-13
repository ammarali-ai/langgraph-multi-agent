"""Coder agent: writes Python and runs it in a subprocess sandbox."""

from __future__ import annotations

from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage

from src.llm import get_llm
from src.state import AgentState


class CodeArtifact(BaseModel):
    """Structured coder output."""
    code: str = Field(..., description="Complete, runnable Python code. No markdown fences.")
    explanation: str = Field(..., description="One paragraph explaining the approach.")


CODER_SYSTEM = """You are the Coder in a multi-agent system.
Write a single, self-contained Python script that addresses the task using the
research findings provided. The script must run with stdlib only unless the task
clearly requires a popular package (numpy, pandas). No markdown fences, no comments
explaining what is obvious. Print results to stdout."""


def _format_findings(state: AgentState) -> str:
    findings = state.get("research_findings", [])
    if not findings:
        return "(no research findings)"
    return "\n".join(f"- {f.get('title','')}: {f.get('snippet','')[:200]}" for f in findings[:6])


async def coder_node(state: AgentState, llm=None, executor=None) -> dict:
    """Coder node. Generates code, executes it, returns code + stdout."""
    llm = llm or get_llm()

    structured = llm.with_structured_output(CodeArtifact)
    artifact: CodeArtifact = await structured.ainvoke([
        SystemMessage(content=CODER_SYSTEM),
        HumanMessage(content=(
            f"Task: {state['task']}\n\n"
            f"Plan:\n" + "\n".join(f"{i+1}. {s}" for i, s in enumerate(state.get('plan', []))) + "\n\n"
            f"Research findings:\n{_format_findings(state)}\n\n"
            f"Previous critique (if any): {state.get('critique', '(none)')}"
        )),
    ])

    if executor is None:
        from src.tools.code_executor import run_python
        executor = run_python

    result = executor(artifact.code)
    return {
        "code": artifact.code,
        "code_output": result.get("stdout", "") + (("\n[stderr] " + result["stderr"]) if result.get("stderr") else ""),
        "messages": [{"role": "coder", "content": artifact.explanation}],
    }
