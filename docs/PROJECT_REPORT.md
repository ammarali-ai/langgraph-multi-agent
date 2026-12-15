---
title: "LangGraph Multi-Agent Research and Coding Assistant"
subtitle: "Project Report"
author: "Muhammad Ammar Ali"
date: "11 December 2026"
---

# Abstract

This project is a system of four cooperating AI agents built with LangGraph [1]. A Planner breaks a
task into steps, a Researcher gathers information from the web, a Coder writes Python and runs it, and
a Critic checks the result and either approves it or sends it back for revision. A person must approve
the plan before any code runs, and the revision loop stops after a fixed number of rounds. The system
runs on Google Gemini's free tier [4] by default or on OpenAI GPT-4o [5], and offers a command-line
demo, a Gradio web page [7] and a FastAPI server [6] with live streaming. All **24 of 24** automatic
tests pass with a fake model and no API key. The system has not yet been run end to end with a live model, so no accuracy or quality figure is claimed; that evaluation is planned as the next phase of work.

Repository: https://github.com/ammarali-ai/langgraph-multi-agent (portfolio project, not client work).

# Introduction

## Background

Single-prompt chatbots give one answer with no visible reasoning and no checking. Multi-agent systems
split a task between specialised agents that can check each other's work. LangGraph models such a
system as a graph of nodes over a shared state, with conditional edges and human-in-the-loop pauses.

## Objectives

1. Show, in a way any audience can watch, how agents split a task and review each other's output.
2. Put a human approval gate before the risky step (running generated code).
3. Guarantee termination: the revision loop must stop whatever the model says.
4. Keep it free to run (Gemini free tier) and testable without any API key.

## Scope

In scope: one task at a time, Python code generation, optional web search through Tavily [8].
Out of scope: secure sandboxing, user accounts, and measured answer quality.

# Design

## Agents and routing

Table 1 lists the agents.

: Table 1. Agents and their roles

| Agent | Output | Notes |
|---|---|---|
| Planner | List of steps (Pydantic `Plan`) | Structured output |
| Researcher | Search query and findings | Calls Tavily; continues without web results if no key |
| Coder | Python code and its output | Runs code in a subprocess with a 15-second timeout |
| Critic | `APPROVED`, `REVISE:code`, `REVISE:research` or `ESCALATE`, a 1 to 10 score and feedback | Reads the round limit from `MAX_ITERATIONS` |

The graph runs START → Planner → Researcher → (human approval) → Coder → Critic. The router sends
work back to the Coder or Researcher, ends it on `APPROVED`, or hands it to a human on `ESCALATE`.
It stops after `MAX_ITERATIONS` rounds (default 3) whatever the model says.

## Design rules

- State is a `TypedDict`. Growing lists (messages, findings) use `operator.add` reducers; other fields
  are replaced on each update.
- Routing functions are pure (no model calls, no I/O), so they are easy to test.
- The round limit is checked in the router before any decision, so the model cannot trap the graph in
  a loop.
- All nodes are `async` so results can stream live.
- The graph pauses before the Coder (`interrupt_before=["coder"]`) for human approval.

## Choice of approach

No live model has been run yet, so the choices below are reasoned design decisions rather than
measured comparisons. A measured comparison (the same ten tasks scored for correctness, cost and
time) is planned as the next step.

- **Agent framework.** LangGraph, CrewAI, AutoGen and a plain LangChain chain were considered.
  LangGraph was chosen because the task needs a loop (the Critic can send work back), a hard stop
  and a pause for human approval. LangGraph expresses all three as graph edges, interrupts and
  checkpoints, which can be unit-tested. CrewAI and AutoGen hide more of the control flow, and a
  plain chain cannot loop.
- **Language model.** Gemini Flash-Lite on the free tier is the default because it costs nothing
  to try. GPT-4o is available through one setting. A small local model was not chosen because such
  models follow structured-output schemas less reliably on a laptop CPU.
- **Routing.** Decisions are read from typed Pydantic fields rather than parsed from free text,
  which removes a common source of routing errors.
- **Code execution.** A subprocess with a timeout is used because it is free and simple for one
  local user. It is not a sandbox and must be replaced (for example by E2B) before any public use.

# Implementation

: Table 2. Technology and versions

| Area | Tool |
|---|---|
| Agent framework | LangGraph 1.3.2, langchain-core 1.9.4 [1], [2] |
| Models | Gemini `gemini-3.5-flash-lite` via langchain-google-genai 4.6.0 (default) or OpenAI GPT-4o |
| Structured output | Pydantic v2 with `with_structured_output` |
| Web search | Tavily (optional) |
| Code execution | Python subprocess with timeout |
| Server and UI | FastAPI 0.167.0 with Server-Sent Events, Gradio 6.33.0 |
| Tracing | LangSmith (optional, off by default) |
| Tests | pytest with pytest-asyncio, Python 3.13 |

Changes on 11 December 2026: the free Gemini option was added
(`src/llm.py`), the Critic's round counter now uses `MAX_ITERATIONS` instead of a hard-coded 3, and the
README layout name was fixed.

# Testing and results

All 24 tests pass (run on 11 December 2026). A fake model returns fixed answers, so the tests check
the graph logic and tools, not a real model's quality. Table 3 groups them by file.

: Table 3. Automatic tests (24 of 24 pass)

| Test file | What it checks |
|---|---|
| `tests/test_state.py` | State schema and partial updates |
| `tests/test_agents.py` | Each agent on its own, with a fake model |
| `tests/test_graph.py` | Whole graph: happy path, code revision loop, round limit, escalation, human pause and resume |
| `tests/test_tools.py` | File writer versioning, executor timeout, search fallback |

Planned validation: a full end-to-end run with a live model (Gemini or OpenAI), using a free Gemini
key.

# Limitations and risks

- Generated code runs as a normal subprocess on the host, not in a sandbox. This is acceptable only for
  a local single-user demo. Use an isolated sandbox (for example a container) before any public use.
- The FastAPI endpoints have no authentication. The server should therefore remain local until authentication is added.
- The human approval gate works in the CLI and graph tests but is not wired into the HTTP API.
- Google may use prompts sent on the free Gemini tier to improve its products [4]. Private or client
  data should therefore be processed only on a paid tier.
- Answer quality depends on the model; the free Flash-Lite model is smaller than GPT-4o.

# Conclusion and next steps

The project shows a complete, tested multi-agent pattern with structured outputs, conditional routing,
a human approval gate and guaranteed termination, at zero running cost. Next steps:

1. Run the CLI demo once with a free Gemini key and record the real output in the README.
2. Add a short screen recording of the Gradio page.
3. Replace the subprocess executor with a real sandbox before any hosted demo.

# References

[1] LangChain, "LangGraph documentation." [Online]. Available: https://langchain-ai.github.io/langgraph/. [Accessed: 11 Dec. 2026].

[2] LangChain, "LangChain Python documentation." [Online]. Available: https://python.langchain.com/. [Accessed: 11 Dec. 2026].

[3] Pydantic, "Pydantic documentation." [Online]. Available: https://docs.pydantic.dev/. [Accessed: 11 Dec. 2026].

[4] Google, "Gemini API documentation." [Online]. Available: https://ai.google.dev/gemini-api/docs. [Accessed: 11 Dec. 2026].

[5] OpenAI, "OpenAI API documentation." [Online]. Available: https://platform.openai.com/docs. [Accessed: 11 Dec. 2026].

[6] FastAPI, "FastAPI documentation." [Online]. Available: https://fastapi.tiangolo.com/. [Accessed: 11 Dec. 2026].

[7] Gradio, "Gradio documentation." [Online]. Available: https://www.gradio.app/docs. [Accessed: 11 Dec. 2026].

[8] Tavily, "Tavily documentation." [Online]. Available: https://docs.tavily.com/. [Accessed: 11 Dec. 2026].

# Appendix A: Reproducibility

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows (source .venv/bin/activate on Linux/macOS)
pip install -r requirements.txt
copy .env.example .env            # then add GEMINI_API_KEY (free, from Google AI Studio)
pytest tests/ -v                  # 24 tests, no key needed
python demos/run_demo.py 2        # end-to-end demo, needs a key
python -m ui.demo                 # Gradio web page
```

# Appendix B: Use of AI tools

This project was built with AI coding assistance; the repository includes a `CLAUDE.md` file of rules
for Claude Code. On 11 December 2026, Claude (Anthropic), acting as AdlNexa's CTO assistant, added the
free Gemini option, fixed the Critic's round counter, re-ran the tests and wrote this report. Muhammad
Ammar Ali chose the project and its design goals and is responsible for it. The author's own verification of the results is recorded by signing the declaration. This report must not be submitted to a university, journal or employer as the author's own unaided work; any such use must follow the institution's AI policy and include this statement.

# Appendix C: Change log

| Date | Change |
|---|---|
| 13 Apr 2026 | First version: four agents, graph, tools, server, UI, tests |
| 11 Dec 2026 | Free Gemini option; Critic uses `MAX_ITERATIONS`; layout name fixed; this report |
