import asyncio
import logging
from typing import Literal

from langgraph.graph import END, START, StateGraph

from app.agents.analysis_agent import run_analysis
from app.agents.database_agent import get_report, list_reports, search_reports
from app.agents.research_agent import run_research
from app.agents.supervisor_agent import create_supervisor_plan
from app.agents.writing_agent import run_writing
from app.workflows.agent_state import AgentState

logger = logging.getLogger(__name__)


async def supervisor_node(state: AgentState) -> dict:
    """Classify the user request and store the structured plan in shared state."""
    logger.info("Supervisor node started")

    plan = await create_supervisor_plan(state["original_request"])

    logger.info("Supervisor selected action: %s", plan.action)

    return {
        "plan": plan,
        "selected_action": plan.action,
        "status": "planning_completed",
    }


async def research_node(state: AgentState) -> dict:
    """Execute the Research Agent using the planned topic."""
    plan = state["plan"]
    topic = plan.topic or state["original_request"]
    max_sources = state.get("max_sources", 5)

    logger.info("Research node started for topic: %s", topic)
    result = await run_research(topic=topic, max_sources=max_sources)

    return {
        "result": result,
        "status": "research_completed",
    }


async def analysis_node(state: AgentState) -> dict:
    """Execute the Business Analysis Agent using the planned topic."""
    plan = state["plan"]
    topic = plan.topic or state["original_request"]
    max_sources = state.get("max_sources", 5)

    logger.info("Analysis node started for topic: %s", topic)
    result = await run_analysis(topic=topic, max_sources=max_sources)

    return {
        "result": result,
        "status": "analysis_completed",
    }


async def writing_node(state: AgentState) -> dict:
    """Execute the Business Writing Agent and persist the output."""
    plan = state["plan"]
    topic = plan.topic or state["original_request"]
    max_sources = state.get("max_sources", 5)
    output_type = plan.output_type or "report"

    logger.info("Writing node started for topic: %s (%s)", topic, output_type)
    result = await run_writing(
        topic=topic,
        max_sources=max_sources,
        output_type=output_type,
        save_to_database=True,
    )

    return {
        "result": result,
        "status": "writing_completed",
    }


async def database_node(state: AgentState) -> dict:
    """Execute database read/search operations requested by the Supervisor."""
    plan = state["plan"]
    action = plan.action

    logger.info("Database node started for action: %s", action)

    if action == "list_reports":
        reports = await asyncio.to_thread(list_reports)
        return {
            "result": {"total": len(reports), "reports": reports},
            "status": "database_completed",
        }

    if action == "search_reports":
        query = (plan.search_query or plan.topic or "").strip()
        if not query:
            raise ValueError("A search query is required to search saved reports.")
        reports = await asyncio.to_thread(search_reports, query)
        return {
            "result": {"query": query, "total": len(reports), "reports": reports},
            "status": "database_completed",
        }

    if action == "get_report":
        if plan.report_id is None:
            raise ValueError("A numeric report_id is required to fetch a report.")
        report = await asyncio.to_thread(get_report, plan.report_id)
        if report is None:
            raise ValueError(f"Report with ID {plan.report_id} was not found.")
        return {
            "result": report,
            "status": "database_completed",
        }

    raise ValueError(f"Unsupported database action: {action}")


def route_from_supervisor(
    state: AgentState,
) -> Literal["research", "analysis", "writing", "database"]:
    """Route workflow execution to the target agent node based on the plan."""
    action = state["selected_action"]

    if action == "research":
        return "research"
    if action == "analyze":
        return "analysis"
    if action == "write":
        return "writing"
    return "database"


workflow = StateGraph(AgentState)

workflow.add_node("supervisor", supervisor_node)
workflow.add_node("research", research_node)
workflow.add_node("analysis", analysis_node)
workflow.add_node("writing", writing_node)
workflow.add_node("database", database_node)

workflow.add_edge(START, "supervisor")
workflow.add_conditional_edges(
    "supervisor",
    route_from_supervisor,
    {
        "research": "research",
        "analysis": "analysis",
        "writing": "writing",
        "database": "database",
    },
)
workflow.add_edge("research", END)
workflow.add_edge("analysis", END)
workflow.add_edge("writing", END)
workflow.add_edge("database", END)

multi_agent_graph = workflow.compile()
