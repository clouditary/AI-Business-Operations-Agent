import logging

from app.agents.research_agent import run_research
from app.agents.llm_services import generate_business_analysis

logger = logging.getLogger(__name__)


async def run_analysis(
    topic: str,
    max_sources: int = 5,
) -> dict:
    logger.info("Analysis started for topic: %s", topic)

    # Step 1: Call research agent
    research_result = await run_research(
        topic=topic,
        max_sources=max_sources,
    )

    # Step 2: Extract research summary
    research_summary = research_result["summary"]

    # Step 3: Extract research sources
    sources = research_result["sources"]

    # Step 4: Check whether research data exists
    if not sources:
        return {
            "topic": topic,
            "research_summary": research_summary,
            "analysis": (
                "Analysis could not be completed because "
                "no relevant research sources were found."
            ),
            "sources": [],
        }

    # Step 5: Generate business analysis
    analysis = await generate_business_analysis(
        topic=topic,
        research_summary=research_summary,
        sources=sources,
    )

    logger.info("Analysis completed for topic: %s", topic)

    # Step 6: Return final analysis
    return {
        "topic": topic,
        "research_summary": research_summary,
        "analysis": analysis,
        "sources": sources,
    }
