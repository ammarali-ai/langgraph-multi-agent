# LangGraph Multi-Agent Research & Coding Assistant

A demonstrable 4-agent system built on **LangGraph 1.x** that decomposes a user task,
researches it on the web, writes Python code that addresses it, and self-critiques
its own output in a bounded revision loop. Includes a FastAPI streaming server,
a Gradio web UI, and a CLI demo.

```
                  ┌─────────┐
         START ──▶│ Planner │
                  └────┬────┘
                       ▼
                ┌────────────┐
         ┌─────▶│ Researcher │
         │      └─────┬──────┘
         │            ▼
         │     ╔══════════════╗  interrupt_before  (HITL gate)
         │     ║  human approves plan + research  ║
         │     ╚══════╤═══════╝
         │            ▼
         │       ┌────────┐
         │  ┌───▶│ Coder  │
         │  │    └────┬───┘
         │  │         ▼
         │  │    ┌────────┐
         │  │    │ Critic │── iteration_count++
         │  │    └────┬───┘
         │  │         │
         │  │  route_from_critic(state)
         │  │         │
         │  │  ┌──────┼─────────┬──────────┐
         │  │  ▼      ▼         ▼          ▼
         │  │ APPR  REVISE:code REVISE:research ESCALATE
         │  │  │      │         │            │
         │  │  ▼      │         │            ▼
         │  │ END     │         │       [Human]──▶END
         │  └────────┘          │
         └─────────────────────┘
```

## Project status (11 December 2026)

| Item | Status |
|---|---|
| Offline test suite | **24 of 24 pass** (no API key needed) |
| End-to-end run with a real model | Not yet done (needs a free Gemini key) |
| Public deployment | Not deployed. Code execution is not sandboxed and the API has no auth, so local use only |
| Accuracy / quality figures | None claimed; none measured yet |

Full write-up: [docs/PROJECT_REPORT.md](docs/PROJECT_REPORT.md).

---

## Why this exists

This is a portfolio project that shows how several AI agents can work together in a way you can
watch, control and test. Each design choice aims to keep the system:

- **Demonstrable in real time** — node-by-node streaming over SSE and Gradio
- **Bounded** — hard `MAX_ITERATIONS` cap on the revision loop, no infinite cycles
- **Testable without API keys** — every agent and the full graph have mocked tests
- **Swappable** — the code executor and search tool sit behind interfaces so you
  can later replace `subprocess` with E2B or `Tavily` with FAISS without touching
  the agents

---

## Architecture decisions and why

| Choice | Why |
|---|---|
| **LangGraph 1.x StateGraph** | Gives explicit shared state, conditional routing and human-in-the-loop interrupts in one library. LangChain's older AgentExecutor is deprecated. |
| **TypedDict state with `operator.add` reducers** | Required by LangGraph; reducers let the Researcher/messages accumulate while last-write-wins fields (plan, code) get overwritten cleanly. |
| **Pydantic v2 `with_structured_output`** | Routing decisions read `state["decision"]` directly — parsing free text is fragile and a common source of routing bugs. Structured output avoids it. |
| **Async node functions everywhere** | Required for token streaming and for `asyncio` tools (httpx, tavily). |
| **Pure routing functions** | Routers contain zero LLM calls and zero I/O. They only inspect state and return a key. This makes them easy to unit-test and they can never block on a network call. |
| **Iteration cap inside the router** | The cap fires regardless of what the LLM decides — the LLM cannot trap itself. |
| **`iteration_count` incremented inside the Critic node, not the router** | Counter changes show up in LangSmith traces. Routers should be observable through their inputs alone. |
| **Gemini (free) or GPT-4o backbone** | Runs on Gemini 3.5 Flash-Lite's free tier by default; set `OPENAI_API_KEY` to use GPT-4o instead. Swap in [src/llm.py](src/llm.py). |
| **Subprocess code executor (v1)** | Free, zero-config. Fine for local single-user demo. Replace with E2B for any public deployment. |
| **Tavily search only (v1)** | Returns LLM-ready snippets. RAG/FAISS deferred to v2 — adds 200 lines of plumbing for marginal demo benefit. |
| **MemorySaver checkpointer** | Required for HITL resume (interrupt_before needs persistent thread state). For prod, swap to PostgresSaver. |
| **HITL gate before Coder only** | The Coder is the highest-blast-radius node (it executes code). One gate keeps demos clean. Two gates double the friction. |
| **Plain FastAPI + sse-starlette, no LangServe** | LangServe wraps Runnables, not StateGraphs. We get cleaner streaming control by handling SSE ourselves. |

---

## Project layout

```
langgraph-multi-agent/
├── README.md                    ← this file
├── CLAUDE.md                    ← project rules / behavior contract
├── requirements.txt
├── .env.example                 ← API key template
├── .gitignore
├── conftest.py                  ← pytest sys.path shim
├── Dockerfile
├── docker-compose.yml
├── src/
│   ├── state.py                 ← AgentState TypedDict + Finding
│   ├── llm.py                   ← shared LLM factory (Gemini or OpenAI)
│   ├── routing.py               ← pure conditional routers + MAX_ITERATIONS
│   ├── graph.py                 ← StateGraph assembly + build_graph()
│   ├── server.py                ← FastAPI streaming server
│   ├── agents/
│   │   ├── planner.py           ← Plan(steps)
│   │   ├── researcher.py        ← ResearchQuery → Tavily → Findings
│   │   ├── coder.py             ← CodeArtifact → subprocess executor
│   │   └── critic.py            ← Critique(decision, feedback, score)
│   └── tools/
│       ├── search.py            ← Tavily wrapper, graceful fallback
│       ├── code_executor.py     ← subprocess sandbox with timeout
│       └── file_writer.py       ← versioned artifact writer
├── ui/
│   └── demo.py                  ← Gradio web UI
├── demos/
│   └── run_demo.py              ← CLI demo with 3 example tasks
├── scripts/
│   └── verify_langsmith.py      ← one-shot tracing test
└── tests/
    ├── test_state.py            ← state schema tests
    ├── test_agents.py           ← per-agent unit tests (mocked LLM)
    ├── test_graph.py            ← compiled graph integration tests (mocked nodes)
    └── test_tools.py            ← tools tests (offline)
```

---

## Quick start

```bash
# 1. Create venv + install
python -m venv .venv
.venv\Scripts\activate                  # Windows PowerShell
pip install -r requirements.txt

# 2. Configure secrets
copy .env.example .env
# Edit .env: GEMINI_API_KEY is enough to run for free (OPENAI_API_KEY, TAVILY_API_KEY and LANGCHAIN_API_KEY are optional)

# 3. Run the offline test suite (no API keys required)
pytest tests/ -v

# 4. Run a CLI demo end-to-end (requires keys)
python demos/run_demo.py 2

# 5. Launch the Gradio UI
python -m ui.demo

# 6. Or launch the FastAPI server
python -m src.server
# then: curl -X POST http://localhost:8000/agent/invoke \
#         -H "Content-Type: application/json" \
#         -d '{"task":"compute the first 10 primes","thread_id":"t1"}'
```

### Docker (one-command deploy)

```bash
docker compose up --build
# API → http://localhost:8000
# UI  → http://localhost:7860
```

---

## State schema ([src/state.py](src/state.py))

```python
class AgentState(TypedDict, total=False):
    task: str                                          # immutable input
    messages: Annotated[list, operator.add]            # accumulating
    research_findings: Annotated[list[Finding], operator.add]  # accumulating
    plan: list[str]                                    # last write wins
    current_step: int
    code: str
    code_output: str
    critique: str
    decision: str           # APPROVED | REVISE:code | REVISE:research | ESCALATE
    iteration_count: int    # bounded by MAX_ITERATIONS
    human_approved: bool
    final_answer: str
```

The two `operator.add` fields are merged when nodes return partial updates; every
other field is overwritten last-write-wins. This is the contract LangGraph
requires — return a `dict` with only the keys you want to change, and never
mutate the state object.

---

## Routing logic ([src/routing.py](src/routing.py))

```python
def route_from_critic(state) -> str:
    if state.get("iteration_count", 0) >= MAX_ITERATIONS:
        return "end"
    decision = state.get("decision", "")
    if decision == "APPROVED":         return "end"
    if decision == "REVISE:code":      return "coder"
    if decision == "REVISE:research":  return "researcher"
    if decision == "ESCALATE":         return "human"
    return "end"  # malformed → fail safe
```

Three independent stop conditions, any one terminates: quality (APPROVED),
iteration cap, or human escalation.

---

## Testing

```bash
pytest tests/ -v
```

Test categories:

- **State** ([tests/test_state.py](tests/test_state.py)) — schema instantiation, partial updates
- **Agents** ([tests/test_agents.py](tests/test_agents.py)) — each agent in isolation with `FakeLLM`
- **Graph** ([tests/test_graph.py](tests/test_graph.py)) — full compiled graph with mocked nodes:
  - happy path → APPROVED → END
  - REVISE:code loop → APPROVED on second pass
  - iteration cap forces termination at `MAX_ITERATIONS`
  - ESCALATE routes to human node, then END
  - HITL `interrupt_before=["coder"]` pauses, then resumes
- **Tools** ([tests/test_tools.py](tests/test_tools.py)) — file writer versioning, executor timeout, search fallback

**No API keys are needed for any test in the suite.** All LLM calls are
replaced by `FakeLLM` instances that return canned Pydantic objects.

---

## Phases of the build (what was done, in order)

### Phase 1 — Architecture design
Designed the AgentState schema, drew the graph topology, defined the routing
decision tree, listed tools per agent, placed the HITL checkpoint, and
specified termination guarantees. **No code written until the design was
confirmed.**

### Phase 2 — Environment + state
Created `requirements.txt` (LangGraph 1.x, langchain-openai, tavily, FastAPI,
Gradio, LangSmith, pytest), `.env.example`, [src/state.py](src/state.py)
with the TypedDict + reducers, [conftest.py](conftest.py) so pytest can
import `src`, and a one-shot LangSmith verification script.

### Phase 3 — Individual agent nodes
Built each agent in isolation, every one returning Pydantic structured output:

- **Planner** ([src/agents/planner.py](src/agents/planner.py)) — `Plan(steps)`
- **Researcher** ([src/agents/researcher.py](src/agents/researcher.py)) —
  generates a `ResearchQuery`, calls Tavily, accumulates `Finding`s
- **Coder** ([src/agents/coder.py](src/agents/coder.py)) — generates
  `CodeArtifact(code, explanation)`, executes via injected `executor`
- **Critic** ([src/agents/critic.py](src/agents/critic.py)) —
  `Critique(decision, feedback, score)`, increments `iteration_count`,
  populates `final_answer` on APPROVED

Every agent accepts `llm=None` and tool dependencies as kwargs so unit tests
can inject `FakeLLM` and never hit OpenAI.

### Phase 4 — Graph assembly + routing
Wrote pure routing functions in [src/routing.py](src/routing.py) and the
`build_graph()` factory in [src/graph.py](src/graph.py) that wires all 5 nodes
(planner, researcher, coder, critic, human), adds conditional edges from the
critic, sets `interrupt_before=["coder"]`, and compiles with `MemorySaver`.
Tests in [tests/test_graph.py](tests/test_graph.py) verify happy path,
revision loop, iteration cap, escalation, and HITL interrupt+resume — all
with mocked node functions.

### Phase 5 — Tools
- [src/tools/search.py](src/tools/search.py) — Tavily client with dedup and
  graceful fallback (returns `[]` when `TAVILY_API_KEY` is unset, returns a
  diagnostic Finding on exception)
- [src/tools/code_executor.py](src/tools/code_executor.py) — subprocess sandbox
  with configurable timeout (default 15s) and stderr capture
- [src/tools/file_writer.py](src/tools/file_writer.py) — versioned artifact
  writer (`artifacts/<slug>/v1.py`, `v2.py`, ...)

### Phase 6 — API + UI + Docker
- [src/server.py](src/server.py) — FastAPI app with `/health`, `/agent/invoke`,
  and `/agent/stream` (SSE via `sse-starlette`)
- [ui/demo.py](ui/demo.py) — Gradio Blocks UI with live activity feed and
  panels for Plan / Research / Code / Final answer
- [demos/run_demo.py](demos/run_demo.py) — CLI demo with 3 canned tasks
- [Dockerfile](Dockerfile) + [docker-compose.yml](docker-compose.yml) — one-command
  deploy of API + UI

## Which approach is best, and why

No live model has been run yet, so this project has **no measured head-to-head comparison** of
frameworks or LLMs. The choices below are design decisions, with the reason for each. A measured
comparison (same 10 tasks, scored for correctness, cost and time) is the next step once a key is
available.

| Question | Options considered | Chosen | Why |
|---|---|---|---|
| Agent framework | LangGraph, CrewAI, AutoGen, a plain LangChain chain | **LangGraph** | The task needs a loop (Critic sends work back), a hard stop and a human approval pause. LangGraph models these directly as graph edges, interrupts and checkpoints, so they can be unit-tested. CrewAI and AutoGen hide more of the control flow; a plain chain cannot loop. |
| LLM | Gemini Flash-Lite (free tier), GPT-4o (paid), a local open model | **Gemini by default, GPT-4o optional** | Costs nothing to try, which matters for a zero-budget portfolio. GPT-4o is one setting away. A local model was left out because small models follow structured-output schemas less reliably on a laptop CPU. |
| Routing | Parse the model's text, or structured output | **Pydantic structured output** | The router reads a typed field instead of guessing from text. |
| Web search | Tavily, plain search scraping, a local RAG index | **Tavily** | Returns short, clean snippets ready for an LLM; RAG adds setup with little gain for a demo. |
| Code execution | Subprocess, E2B cloud sandbox, Docker | **Subprocess (local only)** | Free and simple for one user on their own machine. It is not a sandbox, so it must be replaced before any public use. |

---

## Common failure modes and how this design avoids them

| Failure | Mitigation |
|---|---|
| **Infinite loop** | `MAX_ITERATIONS` hard cap inside the router, checked before any decision logic |
| **Routing decision unparseable** | Pydantic `with_structured_output` enforces the shape; router has a defensive fallback to `end` for anything malformed |
| **State not updating** | All nodes return `dict` partial updates, never mutate state |
| **Streaming not working** | All node functions are `async def`; the graph is consumed via `astream(stream_mode="updates")` |
| **Tool call failure crashing the graph** | Tavily wrapper catches all exceptions and returns a diagnostic `Finding` instead of raising |
| **Untrusted code escaping the host** | v1 uses subprocess (acknowledged single-user only); the `executor` parameter on `coder_node` lets you swap E2B in without touching agent logic |

---

## What's deferred to v2

- **FAISS / RAG retriever** — Tavily-only is enough for the demo
- **E2B sandbox** — drop-in replacement for the subprocess executor
- **PostgresSaver** — replace MemorySaver for multi-process/multi-user persistence
- **HITL in the HTTP path** — request/response is a poor fit; would need WebSocket or session token
- **Auth on the FastAPI endpoints** — no auth in v1, do not deploy publicly as-is

---

## AI assistance

Built with AI coding assistance (see `CLAUDE.md`). The free Gemini option and the
report were added with Claude on 11 December 2026. Details in the
[project report](docs/PROJECT_REPORT.md#10-ai-assistance-and-authorship).

---

## License

For portfolio / educational use.
