from sqlalchemy import or_

from app.database.connection import SessionLocal
from app.database.models import BusinessReport


def report_to_dict(report: BusinessReport | None) -> dict | None:
    """Convert a BusinessReport ORM instance into an API-friendly dictionary."""
    if report is None:
        return None

    return {
        "id": report.id,
        "topic": report.topic,
        "output_type": report.output_type,
        "research_summary": report.research_summary,
        "analysis": report.analysis,
        "generated_content": report.generated_content,
        "sources": report.sources or [],
        "created_at": report.created_at,
    }


def save_report(report_data: dict) -> dict:
    """Persist a generated business report to SQLite and return it as a dict."""
    db = SessionLocal()
    try:
        report = BusinessReport(
            topic=report_data["topic"],
            output_type=report_data["output_type"],
            research_summary=report_data["research_summary"],
            analysis=report_data["analysis"],
            generated_content=report_data["generated_content"],
            sources=report_data.get("sources", []),
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        return report_to_dict(report)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_report(report_id: int) -> dict | None:
    """Retrieve a single report by its ID, or None if not found."""
    db = SessionLocal()
    try:
        report = (
            db.query(BusinessReport)
            .filter(BusinessReport.id == report_id)
            .first()
        )
        return report_to_dict(report)
    finally:
        db.close()


def search_reports(query: str, limit: int = 10) -> list[dict]:
    """Search saved reports by keyword across topic and content fields."""
    db = SessionLocal()
    try:
        pattern = f"%{query}%"
        reports = (
            db.query(BusinessReport)
            .filter(
                or_(
                    BusinessReport.topic.ilike(pattern),
                    BusinessReport.research_summary.ilike(pattern),
                    BusinessReport.analysis.ilike(pattern),
                    BusinessReport.generated_content.ilike(pattern),
                )
            )
            .order_by(BusinessReport.created_at.desc(), BusinessReport.id.desc())
            .limit(limit)
            .all()
        )
        return [report_to_dict(report) for report in reports]
    finally:
        db.close()


def list_reports(limit: int = 20) -> list[dict]:
    """Return the most recently created reports."""
    db = SessionLocal()
    try:
        reports = (
            db.query(BusinessReport)
            .order_by(BusinessReport.created_at.desc(), BusinessReport.id.desc())
            .limit(limit)
            .all()
        )
        return [report_to_dict(report) for report in reports]
    finally:
        db.close()
