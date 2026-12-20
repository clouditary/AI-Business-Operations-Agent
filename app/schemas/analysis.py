from pydantic import BaseModel,Field

from app.schemas.research import ResearchSource

class AnalysisRequest (BaseModel):

    topic: str = Field(
        ...,
        min_length = 3,
        max_length = 500,
        description = "Topic that needs business analysis"
    )

    max_sources: int = Field (
        default = 5,
        ge = 1,
        le = 10,
        description = "Maximum resarch sources"
    )


class AnalysisResponse(BaseModel):

    topic:str

    research_summary: str

    analysis : str

    sources : list [ResearchSource]


