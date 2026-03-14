"""Data-layer package for RSS ingestion and query operations."""

__version__ = "0.1.0"

from .api import query_sources_by_subject, update_db_from_rss_sources

__all__ = [
	"__version__",
	"update_db_from_rss_sources",
	"query_sources_by_subject",
]
