# Day 6 — Dedicated Research Agent & `POST /research` Endpoint

**Date:** 2026-12-13

On Day 6, we built a dedicated **Research Agent** (`app/agents/research_agent.py`) that orchestrates multi-query concurrent web searches, removes duplicate sources, and synthesizes a structured business research report using Groq LLM, exposed via a new `POST /research` FastAPI endpoint.

---

## Agent vs. Tool (Core Concept)

| Aspect | Tool (`web_search`) | Agent (`run_research`) |
| --- | --- | --- |
| **Role** | Performs one specific action | Manages the full end-to-end workflow |
| **Input / Output** | Takes a query and returns raw search results | Takes a research topic and produces a structured report |
| **Execution** | Single function call | Plans queries, runs concurrent searches, deduplicates URLs, and calls LLM analysis |

---

## What Was Done

### 1. Created Research Pydantic Schemas (`app/schemas/research.py`)
Defined input validation and structured output models:
- **`ResearchRequest`**:
  - `topic`: `str` (`min_length=3`, `max_length=500`)
  - `max_sources`: `int` (`default=5`, `ge=1`, `le=10`)
- **`ResearchSource`**:
  - `title: str`, `content: str`, `url: str`
- **`ResearchResponse`**:
  - `topic: str`, `search_queries: list[str]`, `summary: str`, `sources: list[ResearchSource]`

*(Also fixed `max_length=5000` in `app/schemas/chat.py`.)*

---

### 2. Added `generate_answer_from_context()` (`app/agents/llm_services.py`)
Added a dedicated async function for the Research Agent:
- Converts collected search results into formatted JSON context (`json.dumps(..., ensure_ascii=False, indent=2)`).
- Prompts Groq LLM (`temperature=0.2`, `max_completion_tokens=2000`) to act as a business research analyst, stick strictly to the supplied search results, and produce a structured report with:
  1. Executive Summary
  2. Key Findings
  3. Important Insights
  4. Opportunities
  5. Limitations of Available Information

---

### 3. Built the Research Agent (`app/agents/research_agent.py`)
Implemented `run_research(topic: str, max_sources: int = 5)` following a 6-step workflow:
1. **Prepare Search Queries:** Generates two queries (`topic` and `f"{topic} latest developments key findings"`).
2. **Concurrent Web Searches:** Executes both searches in parallel using `asyncio.gather(*(asyncio.to_thread(web_search, query, max_sources) ...), return_exceptions=True)` so one failed search does not crash the other.
3. **Collect Successful Results:** Logs any search exception and merges valid results.
4. **Deduplicate URLs:** Uses `seen_urls` to skip empty or duplicate URLs.
5. **Enforce Source Limit:** Slices results to `max_sources`.
6. **Generate Report:** Calls `generate_answer_from_context(topic, final_sources)` and returns `{ topic, search_queries, summary, sources }`.

---

### 4. Added `POST /research` Endpoint (`app/main.py`)
Connected `ResearchRequest`, `ResearchResponse`, and `run_research` in `app/main.py`, returning `502 Research service failed` with full server-side logging if an unexpected error occurs.

---

## Examples & Test Cases

### Example 1 — Valid Research Request (`POST /research`)
**Request:**
```json
{
  "topic": "Leading AI companies and their AI products",
  "max_sources": 5
}
```

**Response (`200 OK`):**
```json
{
  "topic": "Leading AI companies and their AI products",
  "search_queries": [
    "Leading AI companies and their AI products",
    "Leading AI companies and their AI products latest developments key findings"
  ],
  "summary": "1. Executive Summary\n...\n2. Key Findings\n...",
  "sources": [
    {
      "title": "Example Source Title",
      "content": "Summary snippet from Tavily...",
      "url": "https://example.com/article"
    }
  ]
}
```

### Example 2 — Invalid Input (`422 Unprocessable Entity`)
**Request:**
```json
{
  "topic": "AI",
  "max_sources": 50
}
```
Returns `422` automatically because `topic` must be at least 3 characters and `max_sources` must be between `1` and `10`.

