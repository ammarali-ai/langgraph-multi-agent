# Project Report: LangGraph Multi-Agent Research and Coding Assistant

| | |
|---|---|
| **Author** | Muhammad Ammar Ali |
| **Repository** | https://github.com/ammarali-ai/langgraph-multi-agent |
| **Report date** | 11 December 2026 |
| **Project type** | Portfolio project (personal), not client work |
| **Status** | Code complete; offline test suite passes; not yet run end to end with a real model |

---

## 1. Summary

A system of four AI agents built with LangGraph. A **Planner** breaks a task into steps, a
**Researcher** gathers information from the web, a **Coder** writes Python and runs it, and a
**Critic** checks the result and either approves it or sends it back. A person must approve the
plan before any code runs. The revision loop stops after a fixed number of rounds, so it can never
run forever.

It runs on Google Gemini's free tier by default, or on OpenAI GPT-4o if an OpenAI key is set.

## 2. Problem and goal

Single-prompt chatbots give one answer with no visible reasoning and no checking. The goal was to
show, in a way anyone can watch, how several specialised agents can split up a task, check each
other's work and hand control to a human at the risky step (running code).

## 3. What it does

- Accepts a task in plain English (for example, "compute the first 10 primes").
- **Planner:** returns a list of steps (structured output, Pydantic `Plan`).
- **Researcher:** writes a search query, calls Tavily web search, stores findings. With no Tavily
  key it continues without web results instead of failing.
- **Human approval gate:** the graph pauses before the Coder (`interrupt_before=["coder"]`).
- **Coder:** writes Python, runs it in a subprocess with a 15-second timeout, captures the output.
- **Critic:** returns one of `APPROVED`, `REVISE:code`, `REVISE:research` or `ESCALATE`, with a
  1 to 10 score and feedback.
- **Router:** sends the work back to the Coder or Researcher, ends it, or hands it to a human.
  It stops after `MAX_ITERATIONS` rounds (default 3) whatever the model says.
- Three ways to use it: a command-line demo, a Gradio web page, and a FastAPI server with live
  streaming (Server-Sent Events).

## 4. Architecture

```
START → Planner → Researcher → [human approval] → Coder → Critic
                       ↑                            ↑        │
                       └──── REVISE:research ───────┼────────┤
                                                    └─ REVISE:code
                                       APPROVED or round limit → END
                                       ESCALATE → Human → END
```

Key design rules (see README for the full table):

- State is a `TypedDict`. Lists that grow (messages, findings) use `operator.add` reducers; every
  other field is replaced on each update.
- Routing functions are pure: no model calls and no I/O, so they are easy to test.
- The round limit is checked inside the router before any decision, so the model cannot trap the
  graph in a loop.
- All nodes are `async` so results can stream live.

## 5. Technology

| Area | Tool |
|---|---|
| Agent framework | LangGraph 1.x (tested with 1.3.2), LangChain core 1.x |
| Models | Gemini `gemini-3.5-flash-lite` (free tier, default) or OpenAI GPT-4o |
| Structured output | Pydantic v2 with `with_structured_output` |
| Web search | Tavily (optional) |
| Code execution | Python subprocess with timeout |
| Server / UI | FastAPI + sse-starlette, Gradio |
| Tracing | LangSmith (optional, off by default) |
| Tests | pytest, pytest-asyncio |

## 6. Testing and results

**Automated tests: 24 of 24 pass** (run on 11 December 2026 with Python 3.13, LangGraph 1.3.2,
langchain-core 1.9.4). No API key is needed; a fake model returns fixed answers.

| Test file | What it checks |
|---|---|
| `tests/test_state.py` | State schema and partial updates |
| `tests/test_agents.py` | Each agent on its own, with a fake model |
| `tests/test_graph.py` | Whole graph: happy path, code revision loop, round limit, escalation, human pause and resume |
| `tests/test_tools.py` | File writer versioning, executor timeout, search fallback |

**What has not been tested yet:** a full run with a real model (Gemini or OpenAI). That needs a
free Gemini API key and is the next verification step. No accuracy or quality figures are claimed
for this project, because none have been measured.

## 7. Limitations and risks

- **Code execution is not sandboxed.** Generated code runs as a normal subprocess on the host. This
  is acceptable only for a local, single-user demo. Use an isolated sandbox (for example E2B or a
  container) before any public deployment.
- **No authentication** on the FastAPI endpoints. Do not expose the server to the internet as is.
- The human approval gate works in the CLI and graph tests; it is not wired into the HTTP API.
- **Free Gemini tier:** Google may use prompts sent on the free tier to improve its products. Do not
  send private or client data through it.
- Answer quality depends on the model; the free Flash-Lite model is smaller than GPT-4o.

## 8. How to run

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (use source .venv/bin/activate on Linux/macOS)
pip install -r requirements.txt
copy .env.example .env            # then add GEMINI_API_KEY (free, from Google AI Studio)
pytest tests/ -v                  # 24 tests, no key needed
python demos/run_demo.py 2        # end-to-end demo, needs a key
python -m ui.demo                 # Gradio web page
```

## 9. Next steps

1. Run the CLI demo once with a free Gemini key and record the real output in the README.
2. Add a short screen recording (GIF) of the Gradio UI.
3. Replace the subprocess executor with a real sandbox before any hosted demo.

## 10. AI assistance and authorship

This project was built with AI coding assistance (the repository includes a `CLAUDE.md` file of
rules for Claude Code). On 11 December 2026, Claude (acting as AdlNexa's CTO assistant) added the
free Gemini option, fixed the critic's round counter, re-ran the tests and wrote this report. The
author has reviewed the design and is responsible for the project. Anyone presenting this work
should be able to explain each part without help.

## 11. Change log

| Date | Change |
|---|---|
| 13 Apr 2026 | First version: four agents, graph, tools, server, UI, tests |
| 11 Dec 2026 | Free Gemini option; critic uses `MAX_ITERATIONS`; layout name fixed; this report |
