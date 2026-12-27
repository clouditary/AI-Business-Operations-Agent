from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    JSON,
)

from app.database.connection import Base


class BusinessReport(Base):
    """SQLAlchemy model for persisted business research and writing reports."""

    __tablename__ = "business_reports"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    topic = Column(
        String(500),
        nullable=False,
        index=True,
    )

    output_type = Column(
        String(50),
        nullable=False,
    )

    research_summary = Column(
        Text,
        nullable=False,
    )

    analysis = Column(
        Text,
        nullable=False,
    )

    generated_content = Column(
        Text,
        nullable=False,
    )

    sources = Column(
        JSON,
        nullable=False,
        default=list,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
