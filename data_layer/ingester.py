"""Ingestion pipeline for fetching and storing content."""

import logging
from datetime import datetime, timezone
from typing import Any, Optional
from pydantic import BaseModel, Field

from .models import NewsItem, NewsSource
from .config import Config
from .sources import FetchResult, RSSAdapter
from .db_client import DBClient, DEFAULT_DB_PATH


logger = logging.getLogger(__name__)



class IngestionJobState(BaseModel):
    sources: dict = Field(default_factory=dict, description="Mapping of source names to source urls")
    discovered_items: list[FetchResult] = Field(default_factory=list)
    kept_items: list[NewsItem] = Field(default_factory=list)
    kept_items_created_time: datetime 

    def __str__(self) -> str:
        """Return log-friendly summary of ingestion state."""
        return (
            f"sources={len(self.sources)}, "
            f"discovered={len(self.discovered_items)}, "
            f"kept={len(self.kept_items)}, "
            f"rejected={len(self.discovered_items) - len(self.kept_items)}"
        )


class Ingester:
    def __init__(self, config: Config, db_path: str = str(DEFAULT_DB_PATH)):
        self.config = config
        self.db_client = DBClient(db_path)
        self._state = IngestionJobState(kept_items_created_time=datetime.now(timezone.utc))
        self.rss_adapter = RSSAdapter()  # Reusable adapter
        self._source_id_cache: dict[str, int] = {}

    def ingest(self) -> dict[str, Any]:
        """Run the ingestion process and return ingest stats."""
        self._init_state()
        rejected_count = 0
        accepted_by_url: dict[str, NewsItem] = {}

        for source_name, source_url in self._state.sources.items():
            self.db_client.add_source_if_not_exists(
                NewsSource(
                    name=source_name,
                    source_type="rss",
                    url=source_url,
                    created_at=datetime.utcnow(),
                )
            )

            results = self.rss_adapter.fetch(source_url)
            self.db_client.update_source_fetch_time(source_url)
            self._state.discovered_items.extend(results)

            existing_urls = {
                item.url
                for item in self.db_client.get_news_items_by_urls(
                    [item.result_url for item in results]
                )
            }

            accepted_for_source = 0
            for result in results:
                if result.result_url in existing_urls:
                    rejected_count += 1
                    logger.debug(f"Skipping existing item: {result.result_url}")
                    continue

                if result.result_url in accepted_by_url:
                    rejected_count += 1
                    logger.debug(f"Skipping duplicate item in current run: {result.result_url}")
                    continue

                try:
                    accepted_by_url[result.result_url] = self._news_item_from_fetch_result(result)
                    accepted_for_source += 1
                except Exception as e:
                    rejected_count += 1
                    logger.warning(f"Error processing item {result.result_url}: {e}", exc_info=True)

            logger.info(
                "%s: fetched %d items, accepted %d new items.",
                source_name,
                len(results),
                accepted_for_source,
            )

        self._state.kept_items = list(accepted_by_url.values())

        if len(self._state.kept_items) == 0:
            logger.info("No new items to store. Exiting ingestion.")
            return {
                "total_sources": len(self._state.sources),
                "total_items": len(self._state.discovered_items),
                "new_items": 0,
                "rejected_items": rejected_count,
            }

        logger.debug(f"commiting new items to DB.")
        inserted_count = self.db_client.add_items(self._state.kept_items)

        # Safety accounting in case DB conflict handling dropped extra items.
        rejected_count += max(0, len(self._state.kept_items) - inserted_count)

        return {
            "total_sources": len(self._state.sources),
            "total_items": len(self._state.discovered_items),
            "new_items": inserted_count,
            "rejected_items": rejected_count,
        }

    def _news_item_from_fetch_result(self, result: FetchResult) -> NewsItem:
        """Convert FetchResult to NewsItem."""
        return NewsItem(
            source_id=result.source_url,
            title=result.title,
            url=result.result_url,
            published_at=result.published_at,
            author=result.author,
            content=result.content,
            created_at=self._state.kept_items_created_time,
            updated_at=self._state.kept_items_created_time
        )

    def _init_state(self):
        # init state object with list of sources from config
        self._state.sources = self.config.rss_sources
    
    def close(self) -> None:
        """Close database connections."""
        self.db_client.close()
