# Day 5 — Live Web Search Tool (Tavily) & Multi-Step Agent Loop

**Date:** 2026-12-12

On Day 5, we gave the AI Business Operations Agent the ability to search the live web using **Tavily**, upgraded the LLM service to support a multi-step tool-calling loop, and added server-side error logging.

---

## What Was Done

### 1. Installed `tavily-python` & Added `TAVILY_API_KEY`
We installed `tavily-python` (`0.8.5`) in the virtual environment and added `tavily-python` to `requirements.txt`:

```text
fastapi
uvicorn
python-dotenv
groq
tavily-python
```

In `.env`, we added the Tavily API key (never committed to GitHub):
```env
TAVILY_API_KEY=tvly_your_actual_key_here
```

*(Note: On Windows with Device Guard blocking `venv\Scripts\pip.exe`, `pip.bat` or `python -m pip install tavily-python` is used.)*

---

### 2. Created the Web Search Tool (`app/tools/web_search.py`)
We built `web_search(query: str, max_results: int = 5)` using `TavilyClient`:
- Validates that `TAVILY_API_KEY` is present in `.env`.
- Clamps `max_results` safely between `1` and `10`.
- Calls `client.search(query=query, max_results=max_results, search_depth="basic")`.
- Extracts and returns a clean list of `{ "title", "content", "url" }` objects.

```python
def web_search(query: str, max_results: int = 5):
    max_results = max(1, min(max_results, 10))
    response = client.search(query=query, max_results=max_results, search_depth="basic")

    results = []
    for item in response.get("results", []):
        results.append({
            "title": item.get("title") or "",
            "content": item.get("content") or "",
            "url": item.get("url") or "",
        })
    return results
```

---

### 3. Integrated `web_search` & Multi-Step Tool Loop (`app/agents/llm_services.py`)
We updated `app/agents/llm_services.py` in three key ways:
1. **Registered `web_search` in `tools`:** Added the JSON schema for `web_search(query)` so the Groq model knows when and how to search the web.
2. **Updated the System Prompt:** Instructed the assistant to use `calculator` for math, `web_search` for current/external info (companies, competitors, products, research), never invent URLs or results, and include source URLs when summarizing search results.
3. **Multi-Step Non-Blocking Tool Loop:**
   - Runs up to 5 tool-calling iterations (`for _ in range(5):`) so the model can chain multiple tool calls if needed.
   - Runs `web_search` inside `await asyncio.to_thread(web_search, **arguments)` so synchronous HTTP calls to Tavily do not block FastAPI's async event loop.
   - Serializes tool results with `json.dumps(result)` before sending them back to the LLM.

---

### 4. Added Error Logging (`app/main.py`)
In `POST /chat`, added `logger.exception("Chat endpoint failed: %s", e)` inside the `except` block so any `502 Bad Gateway` failure logs its full Python traceback in the `uvicorn` terminal for easy debugging.

---

## Examples: Testing Both Tools via `POST /chat`

### Example 1 — Live Web Search (`web_search` tool)
**Request:**
```json
{
  "message": "Search the web for Groq API pricing and include a URL."
}
```

**What happens behind the scenes:**
1. The LLM sees the question needs live external pricing info and calls `web_search(query="Groq API pricing")`.
2. `web_search` fetches live results from Tavily in a background thread (`asyncio.to_thread`).
3. The LLM summarizes the returned results and cites the source URL.

**Response (`200 OK`):**
```json
{
  "question": "Search the web for Groq API pricing and include a URL.",
  "answer": "**Groq API pricing (latest available data)** ... Source: https://www.morphllm.com/groq-pricing",
  "model": "openai/gpt-oss-20b"
}
```

### Example 2 — Exact Calculation (`calculator` tool)
**Request:**
```json
{
  "message": "What is 12 * 15?"
}
```

**Response (`200 OK`):**
```json
{
  "question": "What is 12 * 15?",
  "answer": "12 × 15 = **180**",
  "model": "openai/gpt-oss-20b"
}
```
