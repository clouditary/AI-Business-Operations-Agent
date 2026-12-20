import logging

from app.agents.analysis_agent import run_analysis
from app.agents.llm_services import generate_business_writing

logger = logging.getLogger(__name__)


async def run_writing(
    topic: str,
    max_sources: int = 5,
    output_type: str = "report",
) -> dict:
    logger.info("Writing agent started for topic: %s", topic)

    # Step 1: Get research and business analysis
    analysis_result = await run_analysis(
        topic=topic,
        max_sources=max_sources,
    )

    research_summary = analysis_result["research_summary"]
    analysis = analysis_result["analysis"]
    sources = analysis_result["sources"]

    # Step 2: Generate requested business content
    if not sources:
        generated_content = (
            "Content generation could not be completed "
            "because no relevant research sources were found."
        )
    else:
        generated_content = await generate_business_writing(
            topic=topic,
            research_summary=research_summary,
            analysis=analysis,
            output_type=output_type,
        )

    logger.info("Writing agent completed for topic: %s", topic)

    # Step 3: Return complete result
    return {
        "topic": topic,
        "output_type": output_type,
        "research_summary": research_summary,
        "analysis": analysis,
        "generated_content": generated_content,
        "sources": sources,
    }
