# Day 9 — Database Agent & Persistent SQLite Storage

**Date:** 2026-12-26

On Day 9, we integrated **SQLite** using **SQLAlchemy** and built the **Database Agent** (`app/agents/database_agent.py`) so that generated research summaries, business analyses, and written reports are persisted across application restarts. Users can now automatically save generated content, list recent reports, retrieve a report by ID, and search saved reports by keyword.

---

## End-to-End Persistence Workflow

```text
User Request (POST /write)
   │  { topic, max_sources, output_type, save_to_database }
   ▼
Writing Agent (run_writing)
   ├──► Step 1: Calls Analysis Agent ──► Research Agent + Strategic Business Analysis
   ├──► Step 2: Generates formatted content (report / email / executive_summary)
   └──► Step 3: If save_to_database=True and sources exist:
           └──► Database Agent (save_report) ──► SQLite (business_operations.db)
   │
   ▼
WritingResponse (..., report_id)
```

---

## File-by-File Implementation Details

### 1. Database Package & Connection (`app/database/__init__.py` & `app/database/connection.py`)
Created the `app/database/` package and configured the SQLite engine, session factory, and declarative base in `app/database/connection.py`:

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./business_operations.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    """Provide a transactional database session and ensure it closes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

- **`DATABASE_URL`**: Stores the SQLite database file (`business_operations.db`) in the project root.
- **`check_same_thread=False`**: Required when using SQLite across FastAPI request threads.

---

### 2. ORM Model (`app/database/models.py`)
Defined the `BusinessReport` model mapped to the `business_reports` table:

```python
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from app.database.connection import Base


class BusinessReport(Base):
    __tablename__ = "business_reports"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(500), nullable=False, index=True)
    output_type = Column(String(50), nullable=False)
    research_summary = Column(Text, nullable=False)
    analysis = Column(Text, nullable=False)
    generated_content = Column(Text, nullable=False)
    sources = Column(JSON, nullable=False, default=list)
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
```

| Column | Type | Purpose |
| --- | --- | --- |
| `id` | `Integer` | Primary key, auto-incremented report ID |
| `topic` | `String(500)` | Indexed research topic |
| `output_type` | `String(50)` | `report`, `email`, or `executive_summary` |
| `research_summary` | `Text` | Summarized findings from the Research Agent |
| `analysis` | `Text` | Strategic insights from the Analysis Agent |
| `generated_content` | `Text` | Final formatted content from the Writing Agent |
| `sources` | `JSON` | List of source dictionaries (`title`, `url`, `content`) |
| `created_at` | `DateTime` | UTC creation timestamp |

---

### 3. Database Agent (`app/agents/database_agent.py`)
Implemented four core database operations and a serialization helper:

- **`report_to_dict(report)`**: Converts a `BusinessReport` ORM object into a plain dictionary.
- **`save_report(report_data)`**: Inserts a new `BusinessReport`, commits the transaction, refreshes the instance to obtain its `id`, and rolls back on failure.
- **`get_report(report_id)`**: Queries by `BusinessReport.id` and returns the dictionary or `None`.
- **`search_reports(query, limit=10)`**: Performs a case-insensitive `ilike` search across `topic`, `research_summary`, `analysis`, and `generated_content`, ordered newest-first.
- **`list_reports(limit=20)`**: Returns the latest saved reports ordered by `created_at` and `id` descending.

---

### 4. Database API Schemas (`app/schemas/database.py`)
Added Pydantic response schemas for strict API validation:

```python
class ReportResponse(BaseModel):
    id: int
    topic: str
    output_type: str
    research_summary: str
    analysis: str
    generated_content: str
    sources: list[dict]
    created_at: datetime


class ReportSearchResponse(BaseModel):
    total: int
    reports: list[ReportResponse]
```

---

### 5. Writing Agent & Schema Updates (`app/schemas/writing.py` & `app/agents/writing_agent.py`)
- **`app/schemas/writing.py`**:
  - Added `save_to_database: bool = True` to `WritingRequest`.
  - Added `report_id: int | None = None` to `WritingResponse`.
- **`app/agents/writing_agent.py`**:
  - Updated `run_writing()` to accept `save_to_database: bool = True`.
  - Persists the report via `save_report(report_data)` only when `save_to_database` is `True` and `sources` is non-empty, preventing incomplete fallback outputs from being saved.

---

### 6. FastAPI Endpoints & Startup Initialization (`app/main.py`)
- Added `Base.metadata.create_all(bind=engine)` on startup to automatically create `business_operations.db` and the `business_reports` table.
- Updated `POST /write` to pass `save_to_database=request.save_to_database`.
- Added three new endpoints:
  - `GET /reports` — List latest saved reports (`limit` query parameter, `1–100`, default `20`).
  - `GET /reports/search?q=<keyword>` — Search saved reports (registered before `/reports/{report_id}` so `"search"` is not parsed as an integer ID).
  - `GET /reports/{report_id}` — Retrieve a single report by ID (`404 Not Found` if missing).

---

### 7. Dependency & Ignore Updates (`requirements.txt` & `.gitignore`)
- Installed and froze `SQLAlchemy==2.1.10` in `requirements.txt`.
- Added `*.db` and `*.sqlite3` to `.gitignore` so local SQLite databases are excluded from Git.

---

## API Examples & Test Cases

### Example 1 — Generate and Save a Report (`POST /write`)
**Request:**
```json
{
  "topic": "Research AI automation opportunities for small businesses",
  "max_sources": 5,
  "output_type": "report",
  "save_to_database": true
}
```
**Response (`200 OK`):**
```json
{
  "topic": "Research AI automation opportunities for small businesses",
  "output_type": "report",
  "research_summary": "...",
  "analysis": "...",
  "generated_content": "# AI Automation Opportunities...",
  "sources": [
    {
      "title": "AI for Small Business",
      "url": "https://example.com/ai-smb",
      "content": "..."
    }
  ],
  "report_id": 1
}
```

### Example 2 — List Saved Reports (`GET /reports`)
Returns an array of `ReportResponse` objects ordered newest-first.

### Example 3 — Retrieve Report by ID (`GET /reports/1`)
Returns the saved report with `id: 1`, or `404 Not Found` if the ID does not exist.

### Example 4 — Search Reports by Keyword (`GET /reports/search?q=automation`)
**Response (`200 OK`):**
```json
{
  "total": 1,
  "reports": [
    {
      "id": 1,
      "topic": "Research AI automation opportunities for small businesses",
      "output_type": "report",
      "research_summary": "...",
      "analysis": "...",
      "generated_content": "...",
      "sources": [],
      "created_at": "2026-12-26T18:00:00Z"
    }
  ]
}
```

### Example 5 — Generate Without Saving (`POST /write`)
**Request:**
```json
{
  "topic": "Research AI customer support automation",
  "max_sources": 5,
  "output_type": "executive_summary",
  "save_to_database": false
}
```
**Response (`200 OK`):** Returns the generated executive summary with `"report_id": null`.
