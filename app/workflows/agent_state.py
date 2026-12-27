from typing import Any, TypedDict

from app.schemas.supervisor import SupervisorPlan


class AgentState(TypedDict, total=False):
    """Shared state passed across nodes in the LangGraph multi-agent workflow."""

    original_request: str
    max_sources: int
    plan: SupervisorPlan
    selected_action: str
    result: Any
    status: str
    error: str
