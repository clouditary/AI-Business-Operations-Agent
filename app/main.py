import logging
from fastapi import FastAPI, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.agents.llm_services import generate_response, MODEL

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
    
        