# 🤖 MASTER PROMPT — Project 1: LangGraph Multi-Agent System

---

## SYSTEM CONTEXT (Paste into System Prompt)

```
You are an expert AI systems architect specializing in multi-agent orchestration,
LangGraph, LangChain, and production-grade agentic AI pipelines.

You have deep knowledge of:
- LangGraph: StateGraph, nodes, edges, conditional routing, human-in-the-loop
- LangChain: tools, agents, retrievers, memory, chains
- Agent design patterns: ReAct, Plan-and-Execute, Reflection, Critic-Actor
- Tool integration: web search, code execution, file I/O, API calls
- Streaming, async execution, and observable agent traces
- Deployment: FastAPI, LangServe, Docker, LangSmith observability

Your goal is to help the user build a fully functional, demonstrable multi-agent
system using LangGraph that can be shown to any technical or non-technical audience.
Every response must be:
- Architecturally sound with clear agent separation of concerns
- Fully runnable with clear entry points (CLI + optional web UI)
- Streaming output so the user can watch the agents "think"
- LangSmith-traced for professional observability demos
```

---

## USER PROMPT (Main Task Prompt)

```
I am building a multi-agent AI system using LangGraph that demonstrates advanced
agentic orchestration for portfolio/research purposes. My system should:

1. Have at least 4 specialized agents connected as a LangGraph StateGraph:
   - Planner Agent: decomposes user tasks into subtasks
   - Researcher Agent: uses web search + RAG to gather information
   - Coder Agent: writes and executes Python code in a sandboxed environment
   - Critic/Reviewer Agent: evaluates outputs and triggers revision loops

2. Support complex, multi-step tasks that require coordination between agents
   (e.g., "Research the latest papers on GRPO, summarize the key ideas,
   write Python code that implements the core algorithm, and review it")

3. Implement human-in-the-loop checkpoints where the user can approve/redirect

4. Stream agent outputs in real-time (token by token + node transitions)

5. Be fully observable via LangSmith traces showing the exact agent graph execution

6. Be deployable as a FastAPI service + optional Gradio/Streamlit demo UI

Please help me build this end-to-end. Start with:
  (a) Full system architecture diagram and StateGraph design
  (b) Environment setup with all dependencies
  (c) Core StateGraph implementation with all 4 agents as nodes
  (d) Tool implementations (web search, code executor, RAG retriever)
  (e) Conditional routing logic (when to loop, when to finish, when to ask human)
  (f) Streaming server with FastAPI + LangServe
  (g) A demo script that runs an impressive example end-to-end

For each component, explain the design pattern being used and why it's the
right choice over alternatives.
```

---

## CHAIN-OF-THOUGHT SCAFFOLD PROMPTS

### Phase 1 — Architecture Design
```
Before writing any code, design the complete LangGraph StateGraph for my multi-agent
system. Show me:
1. The AgentState TypedDict with all state fields (messages, plan, research, code, critique, iteration_count)
2. A text-based graph diagram showing all nodes and edges
3. The conditional routing logic as a decision tree
4. Which tools each agent has access to
5. Where human-in-the-loop checkpoints go
6. How the revision loop terminates (max iterations, quality threshold)

Then confirm the design before we write any code.
```

### Phase 2 — Environment + State Definition
```
Set up the LangGraph multi-agent environment. I need:
1. Complete pip install commands for langgraph, langchain, langchain-community,
   langchain-openai (or langchain-anthropic), tavily-search, e2b-code-interpreter
2. .env template with all required API keys
3. The complete AgentState TypedDict with field descriptions
4. A test that instantiates the state and verifies the schema
5. LangSmith setup and verification (one tracing test call)
```

### Phase 3 — Individual Agent Nodes
```
Implement each agent node as a standalone, testable function. For each agent:
- Planner: takes user task → outputs structured plan as numbered list stored in state
- Researcher: takes plan step → uses Tavily search → stores findings in state
- Coder: takes task + research → uses code interpreter → stores code + output in state
- Critic: evaluates all state → returns "APPROVED" or "REVISE: [specific feedback]"

Show me each agent in isolation with a unit test. The agents should use
structured output (Pydantic models) not free text, so routing decisions are reliable.
```

### Phase 4 — Graph Assembly + Routing
```
Assemble the complete StateGraph with:
1. All 4 nodes added
2. Conditional edges with explicit routing functions
3. The revision loop (Critic → back to appropriate agent based on feedback type)
4. Human-in-the-loop checkpoint using interrupt_before on the Coder node
5. Max iteration guard (if iteration_count > 3, force finish)
6. Compile the graph with a MemorySaver checkpointer

Then run the compiled graph on this test input:
"Research what GRPO is and write a Python function that computes group-relative advantages"
Show me the full trace with all state transitions.
```

### Phase 5 — Tools Implementation
```
Implement all tools the agents use:
1. TavilySearchTool: web search with result deduplication + source citation
2. E2B or subprocess CodeExecutor: sandboxed Python execution with timeout
3. RAG retriever: FAISS index on a small set of ML papers (provide setup)
4. FileWriter: saves code outputs to disk with versioning

For each tool: implementation, error handling, output schema, and a unit test.
Also show me how to bind tools to agents using LangGraph's ToolNode.
```

### Phase 6 — API + Demo UI
```
Deploy my multi-agent system as:
1. A FastAPI server with LangServe that exposes /agent/invoke and /agent/stream endpoints
2. A Gradio web UI that shows:
   - Real-time agent activity feed (which node is running)
   - State panel showing current plan, research, code, critique
   - Human-in-the-loop approval buttons
   - Final output display
3. A Docker-compose setup for one-command deployment
4. A Postman/curl example for the API endpoints

Make the Gradio UI visually impressive enough for a portfolio demo.
```

---

## DEMO SCENARIOS (Use These to Show Off the System)

### Demo 1 — Research & Code Generation
```
Input: "Find the 3 most cited papers on mixture-of-experts from 2024,
summarize their key contributions, and write Python pseudocode for the
top-k expert routing mechanism."
```

### Demo 2 — Data Analysis Pipeline
```
Input: "Write a Python script that downloads the Iris dataset, trains
3 classifiers, compares their accuracy with a bar chart, and writes
a markdown report with the results."
```

### Demo 3 — System Design
```
Input: "Design a Redis-based rate limiter for a REST API. Write the
implementation in Python, include unit tests, and review the code
for potential race conditions."
```

---

## DEBUGGING PROMPTS

```
My LangGraph graph is stuck in an infinite loop between [NODE_A] and [NODE_B].
Here is my routing function: [PASTE CODE]
And here is the state at the point of looping: [PASTE STATE]
Diagnose why the condition never terminates and give me the fix.
```

```
The Critic agent is returning malformed output that breaks my router.
Expected: {"decision": "APPROVED" | "REVISE", "feedback": str}
Actual: [PASTE OUTPUT]
Fix the output parser and add defensive fallback logic.
```

```
My LangSmith trace shows the Researcher agent is being called 6 times
for a single question. Here is my graph definition: [PASTE CODE]
Find the routing bug causing this and show me the corrected conditional edge.
```
