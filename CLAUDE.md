# CLAUDE.md — Project 1: LangGraph Multi-Agent System

> Drop in project root. Claude Code reads this automatically.

---

## 🎯 Project Identity

**Name:** Multi-Agent Research & Coding Assistant (LangGraph)  
**Goal:** Build a demonstrable 4-agent LangGraph system that any audience can watch
run in real-time and immediately understand the value of multi-agent orchestration.  
**Audience:** Any — recruiters, engineers, researchers, product managers  
**Key Selling Point:** Visible, real-time agent reasoning with human-in-the-loop  
**Timeline:** 2–3 days  

---

## 🧠 Claude Behavior Rules

### Always Do
- Use **LangGraph >= 0.2.0** — older versions have different API (add_node vs node decorator)
- Define **AgentState as TypedDict** not dataclass — LangGraph requires TypedDict
- Use **Pydantic v2** for structured agent outputs — critical for reliable routing
- Always include **max_iterations guard** in every loop to prevent infinite cycles
- Use **async** functions for all agent nodes — enables proper streaming
- Add **LangSmith tracing** from day 1 — makes debugging 10x easier
- Return **full updated state** from each node — LangGraph merges based on reducers
- Use **Annotated[list, operator.add]** for accumulating state fields (messages, research)

### Never Do
- Do NOT use `AgentExecutor` from LangChain — it's deprecated, use LangGraph nodes
- Do NOT put business logic inside routing functions — keep them as pure conditionals
- Do NOT use `RunnableLambda` wrappers — write proper node functions
- Do NOT skip error handling in tool calls — a failing tool should update state gracefully
- Do NOT use global variables for state — everything goes through AgentState
- Do NOT use synchronous `requests` inside async nodes — use `httpx` or `aiohttp`

---

## 📁 Expected Project Structure

```
project1-langgraph/
├── CLAUDE.md                    ← This file
├── README.md                    ← Project overview + demo GIF
├── requirements.txt
├── .env.example                 ← API key template
├── docker-compose.yml
├── src/
│   ├── state.py                 ← AgentState TypedDict definition
│   ├── agents/
│   │   ├── planner.py           ← Planner agent node
│   │   ├── researcher.py        ← Researcher agent node
│   │   ├── coder.py             ← Coder agent node
│   │   └── critic.py            ← Critic/Reviewer agent node
│   ├── tools/
│   │   ├── search.py            ← Tavily web search
│   │   ├── code_executor.py     ← Sandboxed Python execution
│   │   └── rag.py               ← RAG retriever
│   ├── graph.py                 ← StateGraph assembly + compilation
│   ├── routing.py               ← All conditional routing functions
│   └── server.py                ← FastAPI + LangServe deployment
├── ui/
│   └── demo.py                  ← Gradio web UI
├── tests/
│   ├── test_agents.py           ← Unit tests for each agent
│   ├── test_tools.py            ← Unit tests for each tool
│   └── test_graph.py            ← Integration tests
├── notebooks/
│   └── demo_walkthrough.ipynb   ← Jupyter demo for presentations
└── demos/
    └── run_demo.py              ← CLI demo with 3 example inputs
```

---

## 🔑 Key Technical Decisions

| Decision | Value | Reason |
|----------|-------|--------|
| LLM backbone | Claude claude-sonnet-4-20250514 or GPT-4o | Best instruction following for agents |
| Graph framework | LangGraph 0.2+ | Only framework with proper state + human-in-loop |
| Web search | Tavily API | Returns structured, LLM-ready results |
| Code execution | E2B sandbox or subprocess | Safe, isolated Python execution |
| Observability | LangSmith | Native LangGraph integration |
| Serving | FastAPI + LangServe | Standard for production LangGraph APIs |
| Demo UI | Gradio | Fastest path to impressive visual demo |
| State checkpointing | MemorySaver | In-memory for demo; PostgresSaver for prod |

---

## 📐 AgentState Schema

```python
from typing import TypedDict, Annotated
import operator

class AgentState(TypedDict):
    # Immutable inputs
    task: str                           # Original user task
    
    # Accumulating fields (use operator.add reducer)
    messages: Annotated[list, operator.add]      # Full conversation history
    research_findings: Annotated[list, operator.add]  # All research results
    
    # Overwriting fields (last write wins)
    plan: list[str]                     # Current plan steps
    current_step: int                   # Which step we're on
    code: str                           # Latest generated code
    code_output: str                    # Latest execution result
    critique: str                       # Latest critic feedback
    decision: str                       # "APPROVED" | "REVISE" | "ESCALATE"
    iteration_count: int                # Guard against infinite loops
    final_answer: str                   # Output to user
```

---

## 🔄 Graph Topology

```
[START]
   ↓
[Planner] → creates plan
   ↓
[Researcher] → gathers info for current step
   ↓
[Coder] ← human approval checkpoint
   ↓
[Critic]
   ↓
   ├─ "APPROVED" → [END]
   ├─ "REVISE:research" → [Researcher]
   ├─ "REVISE:code" → [Coder]
   └─ "ESCALATE" → [Human] → [END]
   
Max iterations: 3 cycles before forced [END]
```

---

## 🚨 Common Failure Modes

1. **Infinite loop:** Always check `iteration_count` in routing, increment in every cycle
2. **State not updating:** Return `{"field": new_value}` not mutated state object
3. **Streaming not working:** Node functions must be `async def` and use `yield`
4. **Critic stuck on REVISE:** Add structured output with `critique_score: int` and threshold
5. **LangSmith not tracing:** Check `LANGCHAIN_TRACING_V2=true` in `.env`
