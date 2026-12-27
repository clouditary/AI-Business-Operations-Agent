from datetime import datetime
from pydantic import BaseModel


class ReportResponse(BaseModel):
    """Schema for a saved business report."""

    id: int
    topic: str
    output_type: str
    research_summary: str
    analysis: str
    generated_content: str
    sources: list[dict]
    created_at: datetime


class ReportSearchResponse(BaseModel):
    """Schema for report search results."""

    total: int
    reports: list[ReportResponse]
