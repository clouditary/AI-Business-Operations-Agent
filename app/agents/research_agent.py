import asyncio
import logging

from app.tools.web_search import web_search
from app.agents.llm_services import generate_answer_from_context

logger = logging.getLogger(__name__)


async def run_research(
    topic: str,
    max_sources: int = 5,
) -> dict:
    # Step 1: Prepare search queries
    search_queries = [
        topic,
        f"{topic} latest developments key findings",
    ]

    logger.info("Research started for topic: %s", topic)

    # Step 2: Execute multiple searches concurrently
    search_tasks = [
        asyncio.to_thread(
            web_search,
            query,
            max_sources,
        )
        for query in search_queries
    ]

    search_responses = await asyncio.gather(
        *search_tasks,
        return_exceptions=True,
    )

    # Step 3: Collect successful results
    all_results = []
    for response in search_responses:
        if isinstance(response, Exception):
            logger.error("A web search failed: %s", response)
            continue
        all_results.extend(response)

    # Step 4: Remove duplicate URLs
    seen_urls = set()
    unique_sources = []
    for item in all_results:
        url = item.get("url", "")
        if not url or url in seen_urls:
            continue
        seen_urls.add(url)
        unique_sources.append(item)

    # Step 5: Limit final sources to max_sources
    final_sources = unique_sources[:max_sources]

    # Step 6: Generate structured research summary using Groq LLM
    summary = await generate_answer_from_context(
        topic=topic,
        search_results=final_sources,
    )

    logger.info("Research completed. Sources collected: %d", len(final_sources))

    return {
        "topic": topic,
        "search_queries": search_queries,
        "summary": summary,
        "sources": final_sources,
    }
