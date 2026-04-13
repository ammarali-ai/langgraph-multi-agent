"""Gradio demo UI.

Live agent activity feed + state panels. Watches the graph stream and pushes
updates into the UI as each node runs. HITL is disabled here for simplicity —
the CLI demo (demos/run_demo.py) shows the human-in-the-loop flow.
"""

from __future__ import annotations

import json
from dotenv import load_dotenv

load_dotenv()

import gradio as gr

from src.graph import build_graph
from src.state import empty_state

GRAPH = build_graph(enable_hitl=False)


async def run_task(task: str):
    """Generator that yields UI updates as the graph progresses."""
    if not task.strip():
        yield "Please enter a task.", "", "", "", ""
        return

    activity: list[str] = []
    plan_text = ""
    research_text = ""
    code_text = ""
    final_text = ""

    config = {"configurable": {"thread_id": "gradio-session"}}
    async for chunk in GRAPH.astream(empty_state(task), config=config, stream_mode="updates"):
        for node_name, delta in chunk.items():
            activity.append(f"▶ {node_name}")
            if "plan" in delta:
                plan_text = "\n".join(f"{i+1}. {s}" for i, s in enumerate(delta["plan"]))
            if "research_findings" in delta:
                items = delta["research_findings"]
                research_text = "\n\n".join(
                    f"• {f.get('title','')}\n  {f.get('source','')}\n  {f.get('snippet','')[:200]}"
                    for f in items
                )
            if "code" in delta and delta["code"]:
                code_text = delta["code"]
            if "final_answer" in delta and delta["final_answer"]:
                final_text = delta["final_answer"]
            yield "\n".join(activity), plan_text, research_text, code_text, final_text

    activity.append("✓ done")
    yield "\n".join(activity), plan_text, research_text, code_text, final_text


with gr.Blocks(title="LangGraph Multi-Agent Demo", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🤖 LangGraph Multi-Agent System\nPlanner → Researcher → Coder → Critic")
    with gr.Row():
        with gr.Column(scale=2):
            task_in = gr.Textbox(label="Task", lines=3,
                                 placeholder="e.g. Write a Python function that computes the nth Fibonacci number")
            run_btn = gr.Button("Run", variant="primary")
            activity = gr.Textbox(label="Agent activity", lines=8, interactive=False)
        with gr.Column(scale=3):
            plan = gr.Textbox(label="Plan", lines=6, interactive=False)
            research = gr.Textbox(label="Research findings", lines=8, interactive=False)
            code = gr.Code(label="Generated code", language="python")
            final = gr.Textbox(label="Final answer", lines=8, interactive=False)

    run_btn.click(run_task, inputs=task_in, outputs=[activity, plan, research, code, final])

if __name__ == "__main__":
    demo.launch()
