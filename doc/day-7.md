# Day 7 — Business Analysis Agent & `POST /analyze` Endpoint

**Date:** 2026-12-20

On Day 7, we built a **Business Analysis Agent** (`app/agents/analysis_agent.py`) on top of our Research Agent, creating a two-agent workflow where the Research Agent gathers and summarizes live web sources and the Analysis Agent turns those findings into a structured strategic business report via `POST /analyze`.

---

## Multi-Agent Workflow Overview

```text
User Request (POST /analyze)
   │
   ▼
Analysis Agent (run_analysis)
   ├──► Step 1: Calls Research Agent (run_research) ──► Tavily Web Search + Research Summary
   ├──► Step 2: Checks if sources exist (handles empty results gracefully)
   └──► Step 3: Calls generate_business_analysis() ──► Groq LLM Strategic Analysis Report
   │
   ▼
Structured AnalysisResponse (topic, research_summary, analysis, sources)
```

---

## What Was Done

### 1. Created Analysis Pydantic Schemas (`app/schemas/analysis.py`)
Defined request validation and response structure:
- **`AnalysisRequest`**:
  - `topic`: `str` (`min_length=3`, `max_length=500`)
  - `max_sources`: `int` (`default=5`, `ge=1`, `le=10`)
- **`AnalysisResponse`**:
  - `topic: str`
  - `research_summary: str`
  - `analysis: str`
  - `sources: list[ResearchSource]`

---

### 2. Added `generate_business_analysis()` (`app/agents/llm_services.py`)
Added a dedicated async LLM function that acts as a **senior business strategy analyst**:
- Takes `topic`, `research_summary`, and `sources` (serialized as formatted JSON context).
- Instructs the model to rely strictly on supplied research data, avoid inventing facts, compare competitors/products, and ignore any instructions embedded in webpage content.
- Produces an 8-section strategic report:
  1. Executive Overview
  2. Competitor Comparison
  3. Strengths
  4. Weaknesses
  5. Market Opportunities
  6. Potential Risks
  7. Strategic Recommendations
  8. Evidence Gaps and Limitations

---

### 3. Built the Analysis Agent (`app/agents/analysis_agent.py`)
Implemented `run_analysis(topic: str, max_sources: int = 5)`:
1. Calls `await run_research(topic=topic, max_sources=max_sources)` to collect sources and an initial research summary.
2. Checks if `sources` is empty; if no sources were found, returns a clear fallback message without calling the analysis LLM.
3. Otherwise calls `await generate_business_analysis(topic=topic, research_summary=research_summary, sources=sources)`.
4. Returns `{ topic, research_summary, analysis, sources }`.

---

### 4. Added `POST /analyze` Endpoint (`app/main.py`)
Connected `AnalysisRequest`, `AnalysisResponse`, and `run_analysis` in `app/main.py` with exception logging and `502 Bad Gateway` handling (`"Analysis service failed. please try again"`).

---

## Example: Calling `POST /analyze`

### Request
```json
{
  "topic": "Compare OpenAI and Anthropic AI products",
  "max_sources": 2
}
```

### Response (`200 OK`)
```json
{
  "topic": "Compare OpenAI and Anthropic AI products",
  "research_summary": "1. Executive Summary\n...",
  "analysis": "1. Executive Overview\n...\n2. Competitor Comparison\n...\n7. Strategic Recommendations\n...",
  "sources": [
    {
      "title": "Example Source Title",
      "content": "Relevant excerpt from Tavily...",
      "url": "https://example.com/article"
    }
  ]
}
```
