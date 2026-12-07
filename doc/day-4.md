# Day 4 — Tool Calling (Function Calling) & Calculator Tool

**Date:** 2026-12-07

On Day 4, we upgraded the AI assistant from plain text chat to **Tool Calling (Function Calling)** by building a `calculator` tool in `app/tools/calculator.py` and wiring a two-step tool execution loop inside `app/agents/llm_services.py`.

---

## Why Tool Calling?
Large Language Models (LLMs) are great at understanding language, but they can make mistakes on exact arithmetic or cannot access live business data on their own. With **Tool Calling**, the LLM can:
1. Recognize when a user's question needs a tool (for example, a calculation).
2. Return a structured JSON request specifying which tool to run and with what arguments.
3. Let our Python backend execute the real function safely and send the exact result back to the LLM to form the final answer.

---

## What Was Done

### 1. Created the Calculator Tool (`app/tools/calculator.py`)
We implemented a clean Python function `calculator(a: float, b: float, operation: str)` supporting four operations: `add`, `subtract`, `multiply`, and `divide`, with guards for division by zero and unsupported operations:

```python
def calculator(a: float, b: float, operation: str):
    if operation == "add":
        return a + b
    elif operation == "subtract":
        return a - b
    elif operation == "multiply":
        return a * b
    elif operation == "divide":
        if b == 0:
            raise ValueError("cannot divide by zero")
        return a / b
    else:
        raise ValueError("unsupported operation")
```

---

### 2. Registered Tool Schema & Execution Loop (`app/agents/llm_services.py`)
We defined the `tools` schema so Groq's LLM knows the name, description, and required parameters (`a`, `b`, `operation`) of `calculator`:

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "perform basic mathematical calculation",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First number"},
                    "b": {"type": "number", "description": "Second number"},
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                    },
                },
                "required": ["a", "b", "operation"],
                "additionalProperties": False,
            },
        },
    }
]
```

Then inside `generate_response(message: str)`, we added the tool-calling loop:
1. **First LLM call** with `tools=tools` and `tool_choice="auto"`.
2. **Check `assistant_message.tool_calls`:**
   - If **no tool call** is needed (e.g., `"What is a KPI?"`), return `assistant_message.content` directly.
   - If **a tool call is requested**, append the assistant's tool-call message to `messages`, parse `tool_call.function.arguments` with `json.loads(...)`, run `calculator(**arguments)`, append the `"role": "tool"` result message, and make a **second LLM call** to generate the final natural-language answer.

---

### 3. Updated Error Message in `app/main.py`
In `POST /chat`, updated the `502` `HTTPException` detail to `"AI processing failed"`.

---

## Example: How Tool Calling Works End-to-End

### Example 1 — Request That Triggers `calculator`
**1. Request to `POST /chat`:**
```json
{
  "message": "What is 25 multiplied by 14?"
}
```

**2. What happens behind the scenes:**
- **Step 1 (LLM decides to call tool):** Groq returns a `tool_call` for `calculator` with arguments `{"a": 25, "b": 14, "operation": "multiply"}`.
- **Step 2 (Backend executes tool):** `calculator(a=25, b=14, operation="multiply")` returns `350`.
- **Step 3 (Backend sends tool result to LLM):** Appends `{"role": "tool", "tool_call_id": "...", "content": "350"}` to `messages` and calls the LLM again.

**3. Final Response (`200 OK`):**
```json
{
  "question": "What is 25 multiplied by 14?",
  "answer": "25 multiplied by 14 is **350**.",
  "model": "openai/gpt-oss-20b"
}
```

### Example 2 — Normal Request (No Tool Needed)
**1. Request to `POST /chat`:**
```json
{
  "message": "Give one tip to improve warehouse inventory accuracy."
}
```
**2. What happens behind the scenes:**
- `assistant_message.tool_calls` is empty, so the backend skips tool execution and returns the assistant's direct text response.
