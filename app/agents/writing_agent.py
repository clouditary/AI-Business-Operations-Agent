import logging

from app.agents.analysis_agent import run_analysis
from app.agents.database_agent import save_report
from app.agents.llm_services import generate_business_writing

logger = logging.getLogger(__name__)


async def run_writing(
    topic: str,
    max_sources: int = 5,
    output_type: str = "report",
    save_to_database: bool = True,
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

    # Step 3: Prepare report payload
    report_data = {
        "topic": topic,
        "output_type": output_type,
        "research_summary": research_summary,
        "analysis": analysis,
        "generated_content": generated_content,
        "sources": sources,
    }

    # Step 4: Save generated content to database when requested and sources exist
    saved_report = None
    if save_to_database and sources:
        saved_report = save_report(report_data)

    logger.info("Writing agent completed for topic: %s", topic)

    return {
        **report_data,
        "report_id": saved_report["id"] if saved_report else None,
    }
