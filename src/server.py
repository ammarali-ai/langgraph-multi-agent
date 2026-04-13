"""FastAPI server exposing the multi-agent graph.

Endpoints:
    POST /agent/invoke   — run to completion, return final state
    POST /agent/stream   — stream node-by-node updates as Server-Sent Events
    GET  /health         — liveness probe

Uses the LangGraph compiled graph directly (no LangServe wrapper) for full
control over streaming. HITL is disabled in the HTTP path — it's a poor fit
for a stateless request/response shape. Use the Gradio UI or CLI for HITL.
"""

from __future__ import annotations

import json
from typing import AsyncIterator

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

load_dotenv()

from src.graph import build_graph
from src.state import empty_state

app = FastAPI(title="LangGraph Multi-Agent System")
GRAPH = build_graph(enable_hitl=False)


class TaskRequest(BaseModel):
    task: str
    thread_id: str = "default"


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/agent/invoke")
async def invoke(req: TaskRequest) -> dict:
    config = {"configurable": {"thread_id": req.thread_id}}
    final = await GRAPH.ainvoke(empty_state(req.task), config=config)
    return {
        "task": req.task,
        "final_answer": final.get("final_answer", ""),
        "decision": final.get("decision", ""),
        "iterations": final.get("iteration_count", 0),
        "code": final.get("code", ""),
        "code_output": final.get("code_output", ""),
    }


async def _event_stream(task: str, thread_id: str) -> AsyncIterator[dict]:
    config = {"configurable": {"thread_id": thread_id}}
    async for chunk in GRAPH.astream(empty_state(task), config=config, stream_mode="updates"):
        for node_name, node_state in chunk.items():
            yield {
                "event": "node",
                "data": json.dumps({"node": node_name, "state_delta": _serialize(node_state)}),
            }
    yield {"event": "done", "data": "{}"}


def _serialize(d: dict) -> dict:
    """Trim large fields so SSE payloads stay manageable."""
    out = {}
    for k, v in (d or {}).items():
        if isinstance(v, str) and len(v) > 800:
            out[k] = v[:800] + "...(truncated)"
        else:
            out[k] = v
    return out


@app.post("/agent/stream")
async def stream(req: TaskRequest) -> EventSourceResponse:
    return EventSourceResponse(_event_stream(req.task, req.thread_id))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.server:app", host="0.0.0.0", port=8000, reload=False)
