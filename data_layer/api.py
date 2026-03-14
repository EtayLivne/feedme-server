"""Public API entry points for data-layer operations.

Phase 2 wires these entry points to the existing ingestion and storage layer.
"""

from __future__ import annotations

from typing import Any

from sqlalchemy import or_, select, func

from .config import Config
from .db_client import DBClient, DEFAULT_DB_PATH
from .ingester import Ingester
from .models import NewsItem


def update_db_from_rss_sources(config_path: str, db_path: str = str(DEFAULT_DB_PATH)) -> dict[str, Any]:
    """Update the database by reading configured RSS sources.

    Args:
        config_path: Path to the YAML configuration file with RSS sources.
        db_path: Path to the SQLite database file.

    Returns:
        A dictionary with ingestion summary fields.

    Returns:
        A dictionary with ingestion summary fields.
    """
    config = Config.from_yaml(config_path)
    ingester = Ingester(config, db_path=db_path)
    try:
        return ingester.ingest()
    finally:
        ingester.close()


def query_sources_by_subject(subject: str, limit: int = 50, db_path: str = str(DEFAULT_DB_PATH)) -> list[dict[str, Any]]:
    """Query all ingested sources for a specific tag.

    Args:
        subject: Tag to search for.
        limit: Maximum number of matching records to return.
        db_path: Path to the SQLite database file.

    Returns:
        A list of matching records represented as dictionaries.

    """
    tag = subject.strip().lower()
    if not tag:
        return []

    normalized_tags = func.replace(func.lower(func.coalesce(NewsItem.tags, "")), " ", "")
    stmt = (
        select(NewsItem)
        .where(
            or_(
                normalized_tags == tag,
                normalized_tags.like(f"{tag},%"),
                normalized_tags.like(f"%,{tag}"),
                normalized_tags.like(f"%,{tag},%"),
            )
        )
        .order_by(NewsItem.published_at.desc())
        .limit(limit)
    )

    with DBClient(db_path) as db_client:
        items = list(db_client.session.execute(stmt).scalars().all())

    return [
        {
            "title": item.title,
            "url": item.url,
            "published_at": item.published_at.isoformat() if item.published_at else None,
            "source_id": item.source_id,
            "summary": item.summary,
            "tags": item.tags,
        }
        for item in items
    ]
