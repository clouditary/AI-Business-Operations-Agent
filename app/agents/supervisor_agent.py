import json
import logging
import os

from dotenv import load_dotenv
from groq import AsyncGroq

from app.schemas.supervisor import SupervisorPlan

load_dotenv()

logger = logging.getLogger(__name__)

api_key = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing in .env")

if not MODEL:
    raise ValueError("GROQ_MODEL is missing in .env")

supervisor_client = AsyncGroq(api_key=api_key)

SUPERVISOR_SYSTEM_PROMPT = """
You are the Supervisor Agent of an AI Business Operations system.
Analyze the user's request and select exactly one action from the allowlist below.

Allowed actions:
1. "research" - Gather current information and web research on a topic.
   Required fields: topic (string).
2. "analyze" - Perform strategic business analysis (competitors, opportunities, risks) on a topic.
   Required fields: topic (string).
3. "write" - Generate a business report, sales/outreach email, or executive summary and save it.
   Required fields: topic (string), output_type ("report" | "email" | "executive_summary").
4. "list_reports" - List previously saved reports from the database.
5. "search_reports" - Search saved reports in the database by keyword.
   Required fields: search_query (string).
6. "get_report" - Retrieve a specific saved report by its numeric ID.
   Required fields: report_id (integer).

Respond ONLY with a valid JSON object matching this exact schema:
{
  "action": "research | analyze | write | list_reports | search_reports | get_report",
  "topic": "string or null",
  "output_type": "report | email | executive_summary",
  "search_query": "string or null",
  "report_id": "integer or null",
  "reasoning": "Brief explanation of why this action was selected"
}
""".strip()


async def create_supervisor_plan(message: str) -> SupervisorPlan:
    """Ask the LLM to classify user intent into a validated SupervisorPlan."""
    response = await supervisor_client.chat.completions.create(
        model=MODEL,
        temperature=0.1,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SUPERVISOR_SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
    )

    raw_content = response.choices[0].message.content or "{}"
    parsed = json.loads(raw_content)
    return SupervisorPlan.model_validate(parsed)


async def run_supervisor(message: str, max_sources: int = 5) -> dict:
    """Execute the LangGraph multi-agent workflow for a natural-language request."""
    # Local import avoids circular dependency with multi_agent_graph
    from app.workflows.multi_agent_graph import multi_agent_graph

    logger.info("Supervisor workflow started for request: %s", message)

    final_state = await multi_agent_graph.ainvoke(
        {
            "original_request": message,
            "max_sources": max_sources,
        }
    )

    plan: SupervisorPlan = final_state["plan"]

    return {
        "original_request": message,
        "selected_action": final_state["selected_action"],
        "reasoning": plan.reasoning,
        "status": final_state.get("status", "completed"),
        "result": final_state.get("result"),
    }
