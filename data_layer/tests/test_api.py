from __future__ import annotations

from datetime import datetime

import pytest
import yaml
from sqlalchemy import select

from data_layer.api import query_sources_by_subject, update_db_from_rss_sources
from data_layer.db_client import DBClient
from data_layer.models import NewsItem, NewsSource
from data_layer.sources.base import FetchResult


@pytest.fixture()
def db_path(tmp_path) -> str:
    return str(tmp_path / "test.db")


@pytest.fixture()
def config_path(tmp_path) -> str:
    config = {
        "topics": ["serving", "tooling"],
        "sources": {
            "rss": {
                "example": "https://example.com/rss.xml",
            }
        },
        "ingest_schedule": "daily",
        "digest_schedule": "weekly",
        "limits": {
            "per_source_per_week": 5,
            "max_weekly_items": 50,
        },
        "llm": {
            "provider": "openai",
            "model": "gpt-4o-mini",
            "max_tokens_per_day": 8000,
        },
    }

    path = tmp_path / "conf.yaml"
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(config, f, sort_keys=False)
    return str(path)


def test_update_db_from_rss_sources_persists_items_and_returns_stats(monkeypatch, config_path: str, db_path: str) -> None:
    def fake_fetch(_self, source_url: str) -> list[FetchResult]:
        assert source_url == "https://example.com/rss.xml"
        return [
            FetchResult(
                title="Serving Update A",
                result_url="https://example.com/post-a",
                source_url=source_url,
                content="Alpha",
                published_at=datetime(2026, 3, 10, 12, 0, 0),
                author="Author A",
            ),
            FetchResult(
                title="Serving Update B",
                result_url="https://example.com/post-b",
                source_url=source_url,
                content="Beta",
                published_at=datetime(2026, 3, 11, 12, 0, 0),
                author="Author B",
            ),
        ]

    monkeypatch.setattr("data_layer.sources.rss.RSSAdapter.fetch", fake_fetch)

    stats = update_db_from_rss_sources(config_path=config_path, db_path=db_path)

    assert stats["total_sources"] == 1
    assert stats["total_items"] == 2
    assert stats["new_items"] == 2
    assert stats["rejected_items"] == 0

    with DBClient(db_path) as db_client:
        items = list(db_client.session.execute(select(NewsItem)).scalars().all())
        sources = list(db_client.session.execute(select(NewsSource)).scalars().all())

    assert len(items) == 2
    assert {item.url for item in items} == {
        "https://example.com/post-a",
        "https://example.com/post-b",
    }
    assert len(sources) == 1
    assert sources[0].url == "https://example.com/rss.xml"


def test_query_sources_by_subject_filters_by_tag_token(db_path: str) -> None:
    with DBClient(db_path) as db_client:
        db_client.add_source_if_not_exists(
            NewsSource(
                name="Example",
                source_type="rss",
                url="https://example.com/rss.xml",
                created_at=datetime.utcnow(),
            )
        )

        db_client.add_items(
            [
                NewsItem(
                    source_id="https://example.com/rss.xml",
                    title="Relevant Item",
                    url="https://example.com/relevant",
                    content="Relevant content",
                    summary="Relevant summary",
                    tags="ml, Serving ,ops",
                    published_at=datetime(2026, 3, 12, 10, 0, 0),
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                ),
                NewsItem(
                    source_id="https://example.com/rss.xml",
                    title="Irrelevant Item",
                    url="https://example.com/other",
                    content="Other content",
                    summary="Other summary",
                    tags="random,news",
                    published_at=datetime(2026, 3, 11, 10, 0, 0),
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                ),
            ]
        )

    results = query_sources_by_subject("serving", db_path=db_path)

    assert len(results) == 1
    result = results[0]
    assert result["title"] == "Relevant Item"
    assert result["url"] == "https://example.com/relevant"
    assert result["source_id"] == "https://example.com/rss.xml"
