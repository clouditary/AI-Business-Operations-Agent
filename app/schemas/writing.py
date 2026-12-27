from typing import Literal
from pydantic import BaseModel, Field


class WritingRequest(BaseModel):
    topic: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Topic for business content generation",
    )

    max_sources: int = Field(
        default=5,
        ge=1,
        le=10,
    )

    output_type: Literal[
        "report",
        "email",
        "executive_summary",
    ] = Field(
        default="report",
        description="Type of business content to generate",
    )

    save_to_database: bool = True


class WritingResponse(BaseModel):
    topic: str
    output_type: str
    research_summary: str
    analysis: str
    generated_content: str
    sources: list[dict]
    report_id: int | None = None
