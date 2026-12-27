# AI Business Operations Agent — Documentation

Welcome to the documentation for **AI Business Operations Agent**, a FastAPI-based backend project designed to power AI-driven business operations workflows, agents, tools, and reporting.

This folder contains **day-wise progress documentation** written in plain English with code and API examples so anyone (team members, reviewers, or contributors on GitHub) can easily follow what has been built so far.

---

## Day-Wise Progress Index

| Day | Date | Summary | Document |
| --- | --- | --- | --- |
| **Day 1** | 2026-11-28 | Project folder structure, Python `venv`, dependencies, `.gitignore`, `.env`, `requirements.txt`, and starter FastAPI app (`GET /`). | [day-1.md](./day-1.md) |
| **Day 2** | 2026-11-29 | Added `GET /health` endpoint, Pydantic chat schemas (`app/schemas/chat.py`), and started Groq LLM service (`app/agents/llm_services.py`). | [day-2.md](./day-2.md) |
| **Day 3** | 2026-12-05 | Completed `generate_response`, added `POST /chat` endpoint, installed `groq`, fixed parameter/model issues, and verified live responses. | [day-3.md](./day-3.md) |
| **Day 4** | 2026-12-07 | Added `calculator` tool (`app/tools/calculator.py`), implemented Groq tool-calling loop in `llm_services.py`, and updated `/chat` error message. | [day-4.md](./day-4.md) |
| **Day 5** | 2026-12-12 | Added Tavily `web_search` tool (`app/tools/web_search.py`), multi-step non-blocking tool loop, and `/chat` error logging. | [day-5.md](./day-5.md) |
| **Day 6** | 2026-12-13 | Built dedicated Research Agent (`app/agents/research_agent.py`), Pydantic research schemas, `generate_answer_from_context()`, and `POST /research` endpoint. | [day-6.md](./day-6.md) |
| **Day 7** | 2026-12-20 | Built Business Analysis Agent (`app/agents/analysis_agent.py`), analysis schemas, `generate_business_analysis()`, and `POST /analyze` endpoint. | [day-7.md](./day-7.md) |
| **Day 8** | 2026-12-20 | Built Business Writing Agent (`app/agents/writing_agent.py`), writing schemas, `generate_business_writing()`, `POST /write` endpoint, and 5 test cases. | [day-8.md](./day-8.md) |
| **Day 9** | 2026-12-26 | Integrated SQLite with SQLAlchemy, built Database Agent (`app/agents/database_agent.py`), ORM models, database schemas, `GET /reports`, `GET /reports/search`, `GET /reports/{id}`, and auto-save in `POST /write`. | [day-9.md](./day-9.md) |
| **Day 10** | 2026-12-27 | Built Supervisor Agent (`app/agents/supervisor_agent.py`), LangGraph workflow (`app/workflows/multi_agent_graph.py`), shared `AgentState`, and `POST /supervisor` endpoint. | [day-10.md](./day-10.md) |

---

## Current Project Structure

```text
AI-Business-Operations-Agent/
├── app/
│   ├── agents/
│   │   ├── analysis_agent.py # Business Analysis Agent (builds on Research Agent)
│   │   ├── database_agent.py # Database Agent (save, fetch, search, list SQLite reports)
│   │   ├── llm_services.py   # Groq AsyncGroq client, tool-calling, analysis & writing
│   │   ├── research_agent.py # Dedicated Research Agent workflow
│   │   ├── supervisor_agent.py # Supervisor Agent (intent classification & LangGraph runner)
│   │   └── writing_agent.py  # Business Writing Agent (report, email, executive_summary)
│   ├── database/
│   │   ├── __init__.py
│   │   ├── connection.py     # SQLAlchemy SQLite engine, SessionLocal, Base & get_db
│   │   └── models.py         # BusinessReport ORM model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── analysis.py       # Pydantic AnalysisRequest & AnalysisResponse models
│   │   ├── chat.py           # Pydantic ChatRequest & ChatResponse models
│   │   ├── database.py       # Pydantic ReportResponse & ReportSearchResponse models
│   │   ├── research.py       # Pydantic ResearchRequest, ResearchSource & ResearchResponse
│   │   ├── supervisor.py     # Pydantic SupervisorRequest, SupervisorPlan & SupervisorResponse
│   │   └── writing.py        # Pydantic WritingRequest & WritingResponse models
│   ├── tools/
│   │   ├── calculator.py     # Basic math tool (add, subtract, multiply, divide)
│   │   └── web_search.py     # Live web search tool powered by Tavily
│   ├── workflows/
│   │   ├── __init__.py
│   │   ├── agent_state.py    # Shared AgentState TypedDict for LangGraph
│   │   └── multi_agent_graph.py # Compiled LangGraph StateGraph routing all agents
│   └── main.py               # FastAPI application entry point
├── doc/
│   ├── README.md             # Documentation index (this file)
│   ├── day-1.md              # Day 1 setup & base FastAPI app
│   ├── day-2.md              # Day 2 health check, schemas & LLM setup
│   ├── day-3.md              # Day 3 POST /chat endpoint & Groq integration
│   ├── day-4.md              # Day 4 tool calling & calculator tool
│   ├── day-5.md              # Day 5 Tavily web search & multi-step tool loop
│   ├── day-6.md              # Day 6 Research Agent & POST /research endpoint
│   ├── day-7.md              # Day 7 Business Analysis Agent & POST /analyze endpoint
│   ├── day-8.md              # Day 8 Business Writing Agent & POST /write endpoint
│   ├── day-9.md              # Day 9 Database Agent & SQLite persistence
│   └── day-10.md             # Day 10 Supervisor Agent & LangGraph workflow
├── reports/                  # Generated output reports (ignored in git)
├── .env                      # Local environment variables (ignored in git)
├── .gitignore                # Git ignore rules
└── requirements.txt          # Python dependencies
```

---

## Quick Start (Local Setup)

1. **Clone the repository**
   ```bash
   git clone https://github.com/clouditary/AI-Business-Operations-Agent.git
   cd AI-Business-Operations-Agent
   ```

2. **Create and activate a virtual environment**
   - **Windows (PowerShell / CMD):**
     ```powershell
     python -m venv venv
     venv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create a `.env` file** in the project root:
   ```env
   APP_ENV=development
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL=openai/gpt-oss-20b
   TAVILY_API_KEY=your_tavily_api_key_here
   ```

5. **Run the FastAPI server**
   ```bash
   uvicorn app.main:app --reload
   ```
   Open your browser at `http://127.0.0.1:8000` or interactive API docs at `http://127.0.0.1:8000/docs`.
