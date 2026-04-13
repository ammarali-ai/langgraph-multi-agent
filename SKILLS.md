# SKILLS.md — Project 1: LangGraph Multi-Agent System

---

## 🎓 Prerequisites

### Must Have
- [ ] Python intermediate (async/await, TypedDict, dataclasses)
- [ ] Basic LLM API usage (calling OpenAI or Anthropic API)
- [ ] REST API concepts (endpoints, JSON, HTTP methods)
- [ ] Git basics

### Nice to Have
- [ ] LangChain basics (chains, prompts, output parsers)
- [ ] Graph/DAG concepts (nodes, edges, topological sort)
- [ ] Docker basics (build, run, compose)

---

## 📚 Concepts Claude Will Teach You

### 1. LangGraph StateGraph
**What it is:** A directed graph where:
- **Nodes** = Python functions that process and update state
- **Edges** = connections between nodes (fixed or conditional)
- **State** = a TypedDict that flows through the graph and gets updated

```python
# Minimal LangGraph example
from langgraph.graph import StateGraph, END
from typing import TypedDict

class MyState(TypedDict):
    count: int

def increment(state: MyState) -> dict:
    return {"count": state["count"] + 1}

def should_continue(state: MyState) -> str:
    return "increment" if state["count"] < 5 else END

graph = StateGraph(MyState)
graph.add_node("increment", increment)
graph.add_conditional_edges("increment", should_continue)
graph.set_entry_point("increment")
app = graph.compile()
```

**Study:** https://langchain-ai.github.io/langgraph/tutorials/introduction/

---

### 2. Multi-Agent Design Patterns
**Pattern 1: Supervisor** — One orchestrator agent calls specialists
**Pattern 2: Pipeline** — Sequential agents, each enriching state
**Pattern 3: Reflection** — Generator + Critic loop until quality achieved ← We use this

Our system combines Pipeline + Reflection patterns.

**Study:** https://langchain-ai.github.io/langgraph/concepts/multi_agent/

---

### 3. Human-in-the-Loop
**What it is:** Pause graph execution, wait for human input, then resume:
```python
# Pause BEFORE the coder node runs
graph.compile(interrupt_before=["coder"])

# Resume with human approval
app.invoke(None, config={"configurable": {"thread_id": "1"}})
```

**Study:** https://langchain-ai.github.io/langgraph/how-tos/human_in_the_loop/

---

### 4. Structured Outputs for Reliable Routing
**Why it matters:** Routing decisions must be deterministic — can't parse free text:
```python
from pydantic import BaseModel

class CriticOutput(BaseModel):
    decision: Literal["APPROVED", "REVISE"]
    feedback: str
    score: int  # 1-10

# Bind to LLM
critic_llm = llm.with_structured_output(CriticOutput)
```

---

### 5. LangSmith Observability
**What it shows:** Full execution trace with:
- Which nodes ran in what order
- Input/output of every LLM call
- Token usage and latency per step
- State at each node transition

```bash
export LANGCHAIN_TRACING_V2=true
export LANGCHAIN_API_KEY=your_key
export LANGCHAIN_PROJECT=my-multi-agent
```

**Study:** https://docs.smith.langchain.com/

---

## 🛠️ Skills You'll Build

After completing Project 1, you can say:

- ✅ Built a production-grade multi-agent system with LangGraph StateGraph
- ✅ Implemented Planner → Researcher → Coder → Critic pipeline with revision loops
- ✅ Integrated web search, code execution, and RAG as agent tools
- ✅ Added human-in-the-loop checkpoints with streaming real-time output
- ✅ Deployed as FastAPI service with LangServe + Gradio demo UI
- ✅ Traced full agent execution with LangSmith for observability

---

## 🔬 Advanced Topics (After Completion)

| Topic | Resource |
|-------|----------|
| LangGraph Persistence (PostgreSQL) | https://langchain-ai.github.io/langgraph/how-tos/persistence/ |
| Multi-agent communication patterns | https://langchain-ai.github.io/langgraph/concepts/multi_agent/ |
| Time travel / graph replay | https://langchain-ai.github.io/langgraph/concepts/time-travel/ |
| LangGraph Platform deployment | https://langchain-ai.github.io/langgraph/cloud/ |
| Agent memory architectures | https://langchain-ai.github.io/langgraph/concepts/memory/ |
