# Day 3 — Working `POST /chat` Endpoint & Groq LLM Integration

**Date:** 2026-12-05

On Day 3, we completed the Groq LLM integration, wired up the `POST /chat` API endpoint in FastAPI, installed the `groq` SDK, resolved Windows Device Guard and API parameter issues, and verified live AI responses end-to-end.

---

## What Was Done

### 1. Completed `generate_response()` (`app/agents/llm_services.py`)
We finished implementing the asynchronous `generate_response(message: str) -> str` function using Groq's `AsyncGroq` client:

```python
async def generate_response(message: str) -> str:
    response = await client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful AI business assistant. "
                    "Give clear, accurate, and professional answers."
                ),
            },
            {
                "role": "user",
                "content": message,
            },
        ],
        temperature=0.7,
        max_completion_tokens=1000,
    )

    return response.choices[0].message.content or ""
```

**Key fixes made while testing:**
- Used `messages=` (instead of `message=`) as required by `client.chat.completions.create`.
- Set `temperature=0.7` (Groq requires `temperature` to be within `0` to `2`).
- Used `max_completion_tokens=1000` (plural `tokens`).
- Updated `GROQ_MODEL` in `.env` to `openai/gpt-oss-20b` (an active model available on the Groq account).

---

### 2. Added `POST /chat` Endpoint (`app/main.py`)
We connected `ChatRequest`, `ChatResponse`, and `generate_response` in `app/main.py` with `502 Bad Gateway` error handling:

```python
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        answer = await generate_response(request.message)

        return ChatResponse(
            question=request.message,
            answer=answer,
            model=MODEL
        )

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail="llm service request failed.please try again"
        )
```

---

### 3. Installed `groq` & Updated `requirements.txt`
We installed the `groq` Python SDK in the virtual environment and added `groq` to `requirements.txt`:

```text
fastapi
uvicorn
python-dotenv
groq
```

---

### 4. Fixed Windows Device Guard `uvicorn.exe` Block
On Windows machines with Device Guard / Application Control policies, unsigned `.exe` wrappers inside `venv\Scripts\` (such as `uvicorn.exe` and `pip.exe`) can be blocked.
- **Workaround / Fix:** Run modules through `python -m` (`python -m uvicorn app.main:app --reload` and `python -m pip install ...`), or use a `uvicorn.bat` wrapper in `venv\Scripts\` that calls `"%~dp0python.exe" -m uvicorn %*`.

---

## Example: Calling `POST /chat`

1. **Start the server:**
   ```powershell
   venv\Scripts\activate
   python -m uvicorn app.main:app --reload
   ```

2. **Send a `POST /chat` request:**
   ```bash
   curl -X POST http://127.0.0.1:8000/chat ^
     -H "Content-Type: application/json" ^
     -d "{\"message\": \"Say hello in 5 words.\"}"
   ```

3. **Example JSON Response (`200 OK`):**
   ```json
   {
     "question": "Say hello in 5 words.",
     "answer": "Greetings! Hope you're doing well.",
     "model": "openai/gpt-oss-20b"
   }
   ```

4. **Interactive Swagger UI:**
   You can also test `GET /`, `GET /health`, and `POST /chat` directly in the browser at `http://127.0.0.1:8000/docs`.
