"""Source adapters for ingesting content from various sources."""

from .base import SourceAdapter, FetchResult
from .rss import RSSAdapter

__all__ = ["SourceAdapter", "FetchResult", "RSSAdapter"]
