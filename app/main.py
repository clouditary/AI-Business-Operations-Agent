import logging
from fastapi import FastAPI, HTTPException, Query

from app.agents.llm_services import generate_response, MODEL
from app.agents.research_agent import run_research
from app.agents.analysis_agent import run_analysis
from app.agents.writing_agent import run_writing
from app.agents.supervisor_agent import run_supervisor
from app.agents.database_agent import (
    get_report,
    search_reports,
    list_reports,
)

from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.research import ResearchRequest, ResearchResponse
from app.schemas.analysis import AnalysisRequest, AnalysisResponse
from app.schemas.writing import WritingRequest, WritingResponse
from app.schemas.database import ReportResponse, ReportSearchResponse
from app.schemas.supervisor import SupervisorRequest, SupervisorResponse

from app.database.connection import Base, engine
from app.database import models  # noqa: F401 - register ORM models

logger = logging.getLogger(__name__)

# Create database tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Business Operations Agent",
    description="Multi-agent AI business operations platform",
    version="1.0.0",
)


@app.get("/")
def read_root():
    return {"status": "ok", "message": "AI Business Operations Agent is running"}


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Business Operations Agent",
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        answer = await generate_response(request.message)

        return ChatResponse(
            question=request.message,
            answer=answer,
            model=MODEL,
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


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest):
    try:
        result = await run_analysis(
            topic=request.topic,
            max_sources=request.max_sources,
        )

        return AnalysisResponse(**result)

    except Exception as e:
        logger.exception("Analysis endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail="Analysis service failed. Please try again.",
        )


@app.post("/write", response_model=WritingResponse)
async def write_content(request: WritingRequest):
    try:
        result = await run_writing(
            topic=request.topic,
            max_sources=request.max_sources,
            output_type=request.output_type,
            save_to_database=request.save_to_database,
        )

        return WritingResponse(**result)

    except Exception as e:
        logger.exception("Writing endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail=f"Content generation failed: {str(e)}",
        )


@app.get("/reports", response_model=list[ReportResponse])
def get_all_reports(limit: int = Query(default=20, ge=1, le=100)):
    return list_reports(limit=limit)


@app.get("/reports/search", response_model=ReportSearchResponse)
def search_saved_reports(
    q: str = Query(..., min_length=1, description="Search keyword"),
    limit: int = Query(default=10, ge=1, le=50),
):
    reports = search_reports(query=q, limit=limit)
    return ReportSearchResponse(
        total=len(reports),
        reports=reports,
    )


@app.get("/reports/{report_id}", response_model=ReportResponse)
def get_single_report(report_id: int):
    report = get_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@app.post("/supervisor", response_model=SupervisorResponse)
async def supervisor(request: SupervisorRequest):
    try:
        result = await run_supervisor(
            message=request.message,
            max_sources=request.max_sources,
        )
        return SupervisorResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
    except Exception as e:
        logger.exception("Supervisor endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail=f"Supervisor execution failed: {str(e)}",
        )



@app.get("/reports", response_model=list[ReportResponse])
def get_all_reports(limit: int = Query(default=20, ge=1, le=100)):
    return list_reports(limit=limit)


@app.get("/reports/search", response_model=ReportSearchResponse)
def search_saved_reports(
    q: str = Query(..., min_length=1, description="Search keyword"),
    limit: int = Query(default=10, ge=1, le=50),
):
    reports = search_reports(query=q, limit=limit)
    return ReportSearchResponse(
        total=len(reports),
        reports=reports,
    )


@app.get("/reports/{report_id}", response_model=ReportResponse)
def get_single_report(report_id: int):
    report = get_report(report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return report


@app.post("/supervisor", response_model=SupervisorResponse)
async def supervisor(request: SupervisorRequest):
    try:
        result = await run_supervisor(
            message=request.message,
            max_sources=request.max_sources,
        )
        return SupervisorResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
    except Exception as e:
        logger.exception("Supervisor endpoint failed: %s", e)
        raise HTTPException(
            status_code=502,
            detail=f"Supervisor execution failed: {str(e)}",
        )