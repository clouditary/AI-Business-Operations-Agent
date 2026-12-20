import logging
from fastapi import FastAPI, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.research import ResearchRequest, ResearchResponse
from app.schemas.analysis import AnalysisRequest, AnalysisResponse
from app.schemas.writing import WritingRequest, WritingResponse
from app.agents.llm_services import generate_response, MODEL
from app.agents.research_agent import run_research
from app.agents.analysis_agent import run_analysis
from app.agents.writing_agent import run_writing

logger = logging.getLogger(__name__)


app = FastAPI(title="AI Business Operations Agent")


@app.get("/")
def read_root():
    return {"status": "ok", "message": "AI Business Operations Agent is running"}

@app.get("/health")
def health_check():
    return {
        "status":"healthy",
        "service":"Ai business operation agent"
    }


@app.post("/chat",response_model=ChatResponse)
async def chat(request:ChatRequest):
    try:
        answer = await generate_response(request.message)

        return ChatResponse(
            question=request.message,
            answer=answer,
            model=MODEL
        )

    except Exception as e:
        logger.exception("Chat endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail="AI processing failed",
        )


@app.post("/research", response_model=ResearchResponse)
async def research(request: ResearchRequest):
    try:
        result = await run_research(
            topic=request.topic,
            max_sources=request.max_sources,
        )
        return ResearchResponse(**result)
    except Exception as e:
        logger.exception("Research endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail="Research service failed",
        )
    
@app.post("/analyze",response_model=AnalysisResponse)
async def analyze(request:AnalysisRequest):
    try:
        result= await run_analysis(
            topic=request.topic,
            max_sources=request.max_sources,
        )

        return AnalysisResponse(**result)

    except Exception as e:
        logger.exception("Analysis endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail="Analysis service failed. please try again",
        )
        

@app.post("/write", response_model=WritingResponse)
async def write_content(request: WritingRequest):
    try:
        result = await run_writing(
            topic=request.topic,
            max_sources=request.max_sources,
            output_type=request.output_type,
        )

        return WritingResponse(**result)

    except Exception as e:
        logger.exception("Writing endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail=f"Content generation failed: {str(e)}",
        )