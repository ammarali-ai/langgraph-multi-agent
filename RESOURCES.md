# RESOURCES.md — Project 1: LangGraph Multi-Agent

---

## 📦 Installation

```bash
conda create -n langgraph-agent python=3.11 -y
conda activate langgraph-agent

# Core LangGraph stack
pip install langgraph==0.2.50
pip install langchain==0.3.7
pip install langchain-anthropic==0.3.0    # or langchain-openai
pip install langchain-community==0.3.7

# Tools
pip install tavily-python==0.5.0          # Web search API
pip install e2b-code-interpreter==1.0.3   # Sandboxed code execution

# RAG
pip install faiss-cpu==1.9.0
pip install langchain-huggingface==0.1.2  # For embeddings

# Serving
pip install fastapi==0.115.4
pip install uvicorn==0.32.0
pip install langserve==0.3.0
pip install sse-starlette

# UI
pip install gradio==5.6.0

# Observability
pip install langsmith==0.1.143

# Utilities
pip install python-dotenv httpx pydantic==2.9.2

pip freeze > requirements.txt
```

---

## 🔑 Required API Keys (.env.example)

```bash
# Copy to .env and fill in your keys

# LLM (choose one)
ANTHROPIC_API_KEY=sk-ant-...          # https://console.anthropic.com/
OPENAI_API_KEY=sk-...                 # https://platform.openai.com/

# Web Search
TAVILY_API_KEY=tvly-...               # https://tavily.com/ (free tier: 1000 req/mo)

# Code Execution (optional - can use subprocess fallback)
E2B_API_KEY=e2b_...                   # https://e2b.dev/ (free tier: 100 runs/mo)

# Observability
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__...             # https://smith.langchain.com/ (free)
LANGCHAIN_PROJECT=multi-agent-demo
```

---

## 📚 Documentation (Read in This Order)

| Resource | URL | Priority |
|----------|-----|----------|
| LangGraph Intro Tutorial | https://langchain-ai.github.io/langgraph/tutorials/introduction/ | 🔴 Start Here |
| Multi-Agent Concepts | https://langchain-ai.github.io/langgraph/concepts/multi_agent/ | 🔴 Must Read |
| Human-in-the-Loop | https://langchain-ai.github.io/langgraph/how-tos/human_in_the_loop/ | 🔴 Must Read |
| Streaming Guide | https://langchain-ai.github.io/langgraph/how-tos/streaming/ | 🟡 Important |
| LangSmith Quickstart | https://docs.smith.langchain.com/evaluation/tutorials/quickstart | 🟡 Important |
| LangServe Docs | https://python.langchain.com/docs/langserve | 🟢 For deployment |

---

## 🔗 Reference Implementations

| Project | Link | What to Study |
|---------|------|--------------|
| LangGraph Examples (official) | https://github.com/langchain-ai/langgraph/tree/main/examples | Multi-agent patterns |
| GPT Researcher (similar project) | https://github.com/assafelovic/gpt-researcher | Research agent design |
| OpenHands (code agent) | https://github.com/All-Hands-AI/OpenHands | Code execution safety |
| Reflection Agent | https://github.com/langchain-ai/langgraph/blob/main/examples/reflection | Critic pattern |

---

## 🛠️ Tools Reference

### Tavily Search
```python
from tavily import TavilyClient
client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
results = client.search("GRPO algorithm", max_results=5, include_answer=True)
```

### E2B Code Interpreter
```python
from e2b_code_interpreter import Sandbox
with Sandbox() as sandbox:
    execution = sandbox.run_code("print(2 + 2)")
    print(execution.text)  # "4"
```

### LangSmith Trace Viewer
- Dashboard: https://smith.langchain.com
- Every run appears automatically with `LANGCHAIN_TRACING_V2=true`
- Share traces with a public link for portfolio demos
