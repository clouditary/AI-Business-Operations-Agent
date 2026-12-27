# Day 10 — Supervisor Agent & LangGraph Multi-Agent Workflow

**Date:** 2026-12-27

On Day 10, we built the **Supervisor Agent** (`app/agents/supervisor_agent.py`) and orchestrated the entire multi-agent platform using **LangGraph** (`app/workflows/multi_agent_graph.py`). Instead of calling separate endpoints (`/research`, `/analyze`, `/write`, `/reports`) manually, users can now send a single natural-language instruction to `POST /supervisor`, and the Supervisor classifies intent, builds a validated execution plan, and routes the shared state through the LangGraph workflow.

---

## LangGraph Multi-Agent Architecture

```text
User Request (POST /supervisor)
   │  { message, max_sources }
   ▼
┌────────────────────────────┐
│  START                     │
└─────────────┬──────────────┘
              ▼
┌────────────────────────────┐
│  supervisor_node           │  LLM classifies intent -> SupervisorPlan (JSON)
└─────────────┬──────────────┘
              │  route_from_supervisor()
      ┌───────┼─────────┬──────────────┐
      ▼       ▼         ▼              ▼
┌──────────┐ ┌────────┐ ┌───────────┐ ┌──────────────┐
│ research │ │analysis│ │  writing  │ │   database   │
│   node   │ │  node  │ │   node    │ │     node     │
└────┬─────┘ └───┬────┘ └─────┬─────┘ └──────┬───────┘
     │           │            │              │
     └───────────┴────────────┴──────────────┘
                              ▼
                        ┌───────────┐
                        │    END    │
                        └───────────┘
```

### Supported Supervisor Actions (Allowlisted)
1. **`research`** — Runs the Research Agent for current web information.
2. **`analyze`** — Runs the Business Analysis Agent (which internally calls Research Agent).
3. **`write`** — Runs the Business Writing Agent (`report`, `email`, or `executive_summary`) and persists the result to SQLite.
4. **`list_reports`** — Lists previously saved reports via the Database Agent.
5. **`search_reports`** — Searches saved reports in SQLite by keyword.
6. **`get_report`** — Retrieves a specific saved report by its numeric ID.

> **Security Note:** The LLM only selects an allowlisted action and structured parameters. Actual execution is performed strictly by predefined Python functions—the LLM never executes arbitrary SQL or Python code.

---

## File-by-File Implementation Details

### 1. Supervisor Pydantic Schemas (`app/schemas/supervisor.py`)
Defined request, structured plan, and response models:

```python
class SupervisorRequest(BaseModel):
    message: str = Field(..., min_length=3, max_length=5000)
    max_sources: int = Field(default=5, ge=1, le=10)


class SupervisorPlan(BaseModel):
    action: Literal[
        "research",
        "analyze",
        "write",
        "list_reports",
        "search_reports",
        "get_report",
    ]
    topic: str | None = None
    output_type: Literal["report", "email", "executive_summary"] = "report"
    search_query: str | None = None
    report_id: int | None = None
    reasoning: str


class SupervisorResponse(BaseModel):
    original_request: str
    selected_action: str
    reasoning: str
    status: str
    result: Any
```

---

### 2. Shared Workflow State (`app/workflows/__init__.py` & `app/workflows/agent_state.py`)
Defined `AgentState` as a `TypedDict(total=False)` shared across all LangGraph nodes:

```python
class AgentState(TypedDict, total=False):
    original_request: str
    max_sources: int
    plan: SupervisorPlan
    selected_action: str
    result: Any
    status: str
    error: str
```

---

### 3. Supervisor Agent (`app/agents/supervisor_agent.py`)
Implemented two core async functions:
- **`create_supervisor_plan(message: str) -> SupervisorPlan`**:
  Uses Groq `AsyncGroq` with `response_format={"type": "json_object"}` and `temperature=0.1` to classify the user's natural-language request into JSON, then validates it with `SupervisorPlan.model_validate(parsed)`.
- **`run_supervisor(message: str, max_sources: int = 5) -> dict`**:
  Imports `multi_agent_graph` locally (preventing circular imports with `multi_agent_graph.py`), invokes `await multi_agent_graph.ainvoke(...)`, and returns the final structured response dictionary.

---

### 4. LangGraph Workflow (`app/workflows/multi_agent_graph.py`)
Built and compiled the `StateGraph(AgentState)` with five nodes and conditional routing:

- **`supervisor_node(state)`**: Calls `create_supervisor_plan(state["original_request"])` and sets `plan`, `selected_action`, and `status = "planning_completed"`.
- **`research_node(state)`**: Calls `await run_research(...)` and sets `status = "research_completed"`.
- **`analysis_node(state)`**: Calls `await run_analysis(...)` and sets `status = "analysis_completed"`.
- **`writing_node(state)`**: Calls `await run_writing(..., save_to_database=True)` and sets `status = "writing_completed"`.
- **`database_node(state)`**: Executes `list_reports`, `search_reports`, or `get_report` via `asyncio.to_thread(...)` so synchronous SQLite calls do not block the event loop, and sets `status = "database_completed"`.
- **`route_from_supervisor(state)`**: Conditional edge router mapping `selected_action` to `"research"`, `"analysis"`, `"writing"`, or `"database"`.
- **`multi_agent_graph = workflow.compile()`**: Compiles the graph from `START -> supervisor -> [conditional] -> END`.

---

### 5. FastAPI Endpoint (`app/main.py`)
Added `POST /supervisor` accepting `SupervisorRequest` and returning `SupervisorResponse`:
- Returns `400 Bad Request` for `ValueError` (e.g., missing `search_query`, missing `report_id`, or report not found).
- Returns `502 Bad Gateway` for unexpected orchestration or LLM failures.

---

### 6. Dependencies (`requirements.txt`)
Installed and froze `langgraph` along with its dependencies in `requirements.txt`.

---

## API Examples & Test Cases for `POST /supervisor`

### Test 1 — Research Routing (`research`)
**Request:**
```json
{
  "message": "Research the latest AI agent frameworks and explain their important features",
  "max_sources": 5
}
```
**Expected Response (`200 OK`):**
```json
{
  "original_request": "Research the latest AI agent frameworks and explain their important features",
  "selected_action": "research",
  "reasoning": "The user requested current information and research on AI agent frameworks.",
  "status": "research_completed",
  "result": {
    "topic": "latest AI agent frameworks",
    "search_queries": ["latest AI agent frameworks"],
    "summary": "...",
    "sources": []
  }
}
```

### Test 2 — Business Analysis Routing (`analyze`)
**Request:**
```json
{
  "message": "Analyze the AI healthcare market, identify competitors, opportunities and business risks",
  "max_sources": 5
}
```
**Expected:** `selected_action: "analyze"`, `status: "analysis_completed"`.

### Test 3 — Writing + Auto-Save Routing (`write`)
**Request:**
```json
{
  "message": "Research AI automation opportunities for small businesses and prepare a professional sales email for our sales team",
  "max_sources": 5
}
```
**Expected:** `selected_action: "write"`, `status: "writing_completed"`, and `result.report_id` populated from SQLite.

### Test 4 — List Saved Reports (`list_reports`)
**Request:**
```json
{
  "message": "Show me all my previously saved reports",
  "max_sources": 5
}
```
**Expected:** `selected_action: "list_reports"`, `status: "database_completed"`, and `result: { "total": ..., "reports": [...] }`.

### Test 5 — Search Saved Reports (`search_reports`)
**Request:**
```json
{
  "message": "Find all saved reports related to AI automation",
  "max_sources": 5
}
```
**Expected:** `selected_action: "search_reports"`, `status: "database_completed"`, and `result: { "query": "AI automation", "total": ..., "reports": [...] }`.

### Test 6 — Retrieve Specific Report by ID (`get_report`)
**Request:**
```json
{
  "message": "Fetch my saved report with ID 1",
  "max_sources": 5
}
```
**Expected:** `selected_action: "get_report"`, `status: "database_completed"`, and `result` containing report `id: 1`.
