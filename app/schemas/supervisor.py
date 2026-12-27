from typing import Any, Literal
from pydantic import BaseModel, Field


class SupervisorRequest(BaseModel):
    """User request payload for the Supervisor endpoint."""

    message: str = Field(
        ...,
        min_length=3,
        max_length=5000,
        description="Natural language business instruction",
    )

    max_sources: int = Field(
        default=5,
        ge=1,
        le=10,
    )


class SupervisorPlan(BaseModel):
    """Structured execution plan produced by the Supervisor LLM."""

    action: Literal[
        "research",
        "analyze",
        "write",
        "list_reports",
        "search_reports",
        "get_report",
    ]

    topic: str | None = None

    output_type: Literal[
        "report",
        "email",
        "executive_summary",
    ] = "report"

    search_query: str | None = None
    report_id: int | None = None
    reasoning: str


class SupervisorResponse(BaseModel):
    """Final response returned by the Supervisor endpoint."""

    original_request: str
    selected_action: str
    reasoning: str
    status: str
    result: Any
