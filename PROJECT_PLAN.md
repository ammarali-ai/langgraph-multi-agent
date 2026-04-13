# PROJECT_PLAN.md — Project 1: LangGraph Multi-Agent

---

## 🗓️ 3-Day Sprint Plan

### Day 1 — Architecture + Core Graph
**Time:** 4–5 hours

- [ ] Design AgentState schema and graph topology on paper first
- [ ] Set up environment + API keys (.env)
- [ ] Implement AgentState TypedDict
- [ ] Build Planner agent (no tools, just LLM + structured output)
- [ ] Build stub nodes for Researcher, Coder, Critic (return dummy state)
- [ ] Assemble StateGraph with all nodes + conditional routing
- [ ] Run end-to-end smoke test with stub nodes
- [ ] Verify LangSmith trace shows correct graph traversal

**Deliverable:** Graph compiles and runs without errors. Trace visible in LangSmith.

---

### Day 2 — Tools + Real Agent Logic
**Time:** 4–5 hours

- [ ] Implement Tavily web search tool with deduplication
- [ ] Implement sandboxed code executor (E2B or subprocess)
- [ ] Implement Researcher agent with real search tool
- [ ] Implement Coder agent with code executor
- [ ] Implement Critic agent with structured Pydantic output
- [ ] Test revision loop (make Critic reject intentionally, verify re-routing)
- [ ] Add human-in-the-loop interrupt before Coder
- [ ] Run full pipeline on Demo Scenario 1

**Deliverable:** Full pipeline runs on real examples. Revision loops work. Human checkpoint tested.

---

### Day 3 — UI + Deployment + Polish
**Time:** 3–4 hours

- [ ] Build FastAPI + LangServe server
- [ ] Build Gradio demo UI with real-time agent activity feed
- [ ] Test streaming endpoint
- [ ] Write Docker-compose for one-command startup
- [ ] Record a demo GIF/video
- [ ] Write README.md with architecture diagram + demo
- [ ] Push to GitHub

**Deliverable:** Live demo runnable by anyone with API keys. GitHub repo with README.

---

## 📊 Success Criteria

| Criterion | Pass |
|-----------|------|
| All 4 agents functional | ✅ Required |
| Revision loop works (Critic → re-run) | ✅ Required |
| Streaming output visible | ✅ Required |
| LangSmith trace shows full graph | ✅ Required |
| README with architecture diagram | ✅ Required |
| Gradio UI demo | 🥇 Bonus |
| Docker deployment | 🥇 Bonus |
| Demo video/GIF in README | 🥇 Bonus |

---

## 💰 API Cost Estimate

| Component | Cost per demo run |
|-----------|------------------|
| Claude claude-sonnet-4-20250514 (4 agents × 3 loops) | ~$0.10–0.30 |
| Tavily search (10 queries) | ~$0.01 |
| E2B sandbox | Free tier: 100 runs/month |
| LangSmith | Free tier: 5k traces/month |
| **Total per demo** | **~$0.15–0.35** |
