# CLAUDE.md

Notes for Claude Code (or any AI coding assistant) working in this repository. This file describes
the code as it is today. The original build plan is kept in `PROJECT_PLAN.md`, `PROMPT.md`,
`SKILLS.md` and `RESOURCES.md` for history only; where they disagree with this file, this file wins.

## What this project is

A four-agent assistant built with LangGraph 1.x: **Planner -> Researcher -> (human approval) ->
Coder -> Critic**, with a bounded revision loop. It ships a FastAPI streaming server, a Gradio UI and
a CLI demo. By default it runs on Gemini's free tier; OpenAI is optional.

Status (December 2026): 24 offline tests pass. It has **not yet been run end to end with a live
model**, and no quality or accuracy figure exists. Do not claim one.

## Ground rules

- **State** is a `TypedDict` in `src/state.py`. Accumulating fields use `Annotated[list, operator.add]`.
  Nodes return only the fields they change.
- **Routing functions in `src/routing.py` are pure.** No LLM calls, no I/O. The iteration cap
  (`MAX_ITERATIONS`) is enforced in the router so the LLM cannot loop forever. `iteration_count`
  is incremented in the Critic node.
- **Structured output** (Pydantic v2 `with_structured_output`) drives every routing decision. Do not
  parse free text to route.
- **All agent nodes are `async`.** Use async clients in nodes, never blocking `requests`.
- **The LLM is created only in `src/llm.py`.** Gemini is the default; `OPENAI_API_KEY` or
  `LLM_PROVIDER=openai` switches to GPT-4o. Do not hard-code a model name anywhere else.
- **Human-in-the-loop:** with `enable_hitl=True`, `build_graph()` compiles with `interrupt_before=["coder"]` and a `MemorySaver`
  checkpointer. Keep both, or the approval gate stops working.
- **Tools fail gracefully:** a missing Tavily key returns no results instead of raising.
- **Security:** `src/tools/code_executor.py` runs generated code in a subprocess with a timeout. It
  is **not a sandbox**, and the API has no authentication. Local use only; never deploy publicly
  without a real sandbox (for example E2B) and auth.
- Never commit `.env` or any key.
- Keep the AI-use section in the README and reports. Polishing must never soften the "not yet run
  with a live model" statement.

## Layout

| Path | What it holds |
|---|---|
| `src/state.py` | `AgentState` and `Finding` |
| `src/llm.py` | Shared LLM factory (Gemini or OpenAI) |
| `src/agents/` | `planner.py`, `researcher.py`, `coder.py`, `critic.py` |
| `src/tools/` | `search.py` (Tavily), `code_executor.py`, `file_writer.py` |
| `src/routing.py`, `src/graph.py` | Routers and graph assembly (`build_graph()`) |
| `src/server.py` | FastAPI server with SSE streaming |
| `ui/demo.py`, `demos/run_demo.py` | Gradio UI and CLI demo |
| `tests/` | State, agent, graph and tool tests; all LLM calls are faked |
| `docs/PROJECT_REPORT.md` | Source of the project and final submission reports |

## Common commands

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add GEMINI_API_KEY (free) to run live; tests need no key
pytest tests/ -q                # 24 tests, offline
python demos/run_demo.py 2      # needs a key; 1-3 picks an example task
python -m ui.demo               # Gradio UI
python -m src.server            # FastAPI on http://localhost:8000
```

When you add a dependency, add it to `requirements.txt` only if the code imports it.
