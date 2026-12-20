# Day 8 — Business Writing Agent & `POST /write` Endpoint

**Date:** 2026-12-20

On Day 8, we added a **Business Writing Agent** (`app/agents/writing_agent.py`) that builds on top of both the Research Agent and Business Analysis Agent. Given a topic and desired `output_type` (`report`, `email`, or `executive_summary`), the system gathers live web research, performs strategic analysis, and generates polished business content through the `POST /write` FastAPI endpoint.

---

## End-to-End 3-Agent Pipeline

```text
User Request (POST /write)
   │  { topic, max_sources, output_type }
   ▼
Writing Agent (run_writing)
   ├──► Step 1: Calls Analysis Agent (run_analysis)
   │       └──► Calls Research Agent (run_research) ──► Tavily Web Search + Summary
   │       └──► Generates 8-section Strategic Business Analysis
   ├──► Step 2: Checks if sources exist (returns safe fallback if empty)
   └──► Step 3: Calls generate_business_writing() ──► Formats content as report / email / executive_summary
   │
   ▼
WritingResponse (topic, output_type, research_summary, analysis, generated_content, sources)
```

---

## What Was Done

### 1. Created Writing Pydantic Schemas (`app/schemas/writing.py`)
Defined strict input validation and output structure:
- **`WritingRequest`**:
  - `topic`: `str` (`min_length=3`, `max_length=500`)
  - `max_sources`: `int` (`default=5`, `ge=1`, `le=10`)
  - `output_type`: `Literal["report", "email", "executive_summary"]` (`default="report"`)
- **`WritingResponse`**:
  - `topic: str`
  - `output_type: str`
  - `research_summary: str`
  - `analysis: str`
  - `generated_content: str`
  - `sources: list[dict]`

---

### 2. Added `generate_business_writing()` (`app/agents/llm_services.py`)
Added an async LLM generation function tailored for business writing:
- Supports three format-specific instruction profiles:
  - **`report`**: Professional markdown business research report with title, executive overview, research findings, competitor insights, opportunities, risks, recommendations, and conclusion.
  - **`email`**: Professional sales-team email with subject line, greeting, concise summary, business opportunities, recommended next steps, and closing.
  - **`executive_summary`**: Decision-focused brief for senior management highlighting key findings, business impact, opportunities, risks, and recommended actions.
- Enforces strict grounding rules: uses only the supplied research and analysis, avoids inventing facts, labels uncertain information clearly, and treats source material as data rather than instructions (`temperature=0.3`, `max_completion_tokens=3000`).

---

### 3. Built the Writing Agent (`app/agents/writing_agent.py`)
Implemented `run_writing(topic: str, max_sources: int = 5, output_type: str = "report")`:
1. Calls `await run_analysis(topic=topic, max_sources=max_sources)` to retrieve `research_summary`, `analysis`, and `sources`.
2. If `sources` is empty, returns a safe fallback message without calling the writing LLM.
3. Otherwise calls `await generate_business_writing(...)` with the requested `output_type`.
4. Returns `{ topic, output_type, research_summary, analysis, generated_content, sources }`.

---

### 4. Added `POST /write` Endpoint (`app/main.py`)
Connected `WritingRequest`, `WritingResponse`, and `run_writing` in `app/main.py` with exception logging and `502 Bad Gateway` handling (`Content generation failed: ...`).

---

## 5 Test Cases for `POST /write`

You can run these directly in Swagger UI (`http://127.0.0.1:8000/docs`) under `POST /write`.

### Test 1 — Full Markdown Business Report (`report`)
```json
{
  "topic": "Leading AI code assistant tools for enterprise engineering teams",
  "max_sources": 5,
  "output_type": "report"
}
```
**Expected:** `200 OK` with `output_type: "report"` and a structured markdown report in `generated_content`.

---

### Test 2 — Sales Team Outreach / Briefing Email (`email`)
```json
{
  "topic": "Cloud cost optimization platforms and FinOps adoption trends",
  "max_sources": 4,
  "output_type": "email"
}
```
**Expected:** `200 OK` with `output_type: "email"` and a ready-to-send email (subject line, greeting, summary, opportunities, next steps, sign-off).

---

### Test 3 — Senior Management Executive Summary (`executive_summary`)
```json
{
  "topic": "AI code assistant market trends",
  "max_sources": 2,
  "output_type": "executive_summary"
}
```
**Expected:** `200 OK` with `output_type: "executive_summary"`, 2 unique sources, and a concise decision-focused summary.

---

### Test 4 — Default Values Check (Omit Optional Fields)
```json
{
  "topic": "Enterprise RAG adoption challenges in healthcare"
}
```
**Expected:** `200 OK` using defaults `max_sources: 5` and `output_type: "report"`.

---

### Test 5 — Invalid Input Validation (`422 Unprocessable Entity`)
```json
{
  "topic": "AI",
  "max_sources": 20,
  "output_type": "blog_post"
}
```
**Expected:** `422 Unprocessable Entity` because `topic` is shorter than 3 characters, `max_sources` exceeds 10, and `"blog_post"` is not in `["report", "email", "executive_summary"]`.
