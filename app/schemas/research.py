from pydantic import BaseModel, Field 

class ResearchRequest(BaseModel):

    topic: str = Field(
        ...,
        min_length = 3,
        max_length = 500,
        description = "Topic that needs to be researched"
    )

    max_sources: int = Field(

        default = 5,
        ge = 1,
        le = 10,
        description="Maximum number of sources to return",

    )

#  Individual source schema
class ResearchSource(BaseModel):

    title : str
    content : str 
    url : str


# filnal reacsrch response schema


class ResearchResponse(BaseModel):
    topic: str
    search_queries: list[str]
    summary: str
    sources: list[ResearchSource]

