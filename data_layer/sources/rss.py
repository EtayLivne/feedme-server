"""RSS/Atom feed adapter."""

from datetime import datetime
import logging
from typing import Optional
import time
import re
from html import unescape

import feedparser
import httpx

from .base import SourceAdapter, FetchResult


logger = logging.getLogger(__name__)


class RSSAdapter(SourceAdapter):
    """Adapter for RSS/Atom feeds. Stateless - can be reused for multiple sources."""
    
    def __init__(self, timeout: int = 30, proxy: Optional[str] = None):
        """
        Initialize RSS adapter.
        
        Args:
            timeout: Request timeout in seconds (default: 30)
            proxy: HTTP proxy URL (e.g., "http://proxy.example.com:8080")
        """
        self.timeout = timeout
        self.proxy = proxy
    
    @property
    def source_type(self) -> str:
        return "rss"
    
    def fetch(self, source_url: str) -> list[FetchResult]:
        """
        Fetch items from RSS/Atom feed.
        
        Args:
            source_url: The URL of the RSS/Atom feed to fetch
            
        Returns:
            List of FetchResult objects
        """
        try:
            # Build headers with User-Agent to bypass Cloudflare
            headers = {
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
            }
            
            # Fetch the feed content
            # Note: verify=False disables SSL verification for corporate proxy environments
            # TODO: Configure proper CA certificate for production use
            with httpx.Client(verify=False, proxy=self.proxy) as client:
                response = client.get(
                    source_url,
                    headers=headers,
                    timeout=self.timeout,
                    follow_redirects=True
                )
                response.raise_for_status()
                content = response.text
            
            # Parse the feed
            feed = feedparser.parse(content)
            
            if feed.bozo:
                # Feed has errors, but might still be parseable
                if hasattr(feed, 'bozo_exception'):
                    logger.warning(f"Feed parse error for {source_url}: {feed.bozo_exception}")
            
            results = []
            for entry in feed.entries:
                result = self._parse_entry(entry, source_url)
                if result:
                    results.append(result)
            
            return results
            
        except httpx.HTTPError as e:
            logger.error(f"HTTP error fetching {source_url}: {e}")
            return []
        except Exception as e:
            logger.error(f"Error fetching RSS feed {source_url}: {e}", exc_info=True)
            return []
    
    def _parse_entry(self, entry, source_url: str) -> Optional[FetchResult]:
        """Parse a single feed entry into a FetchResult."""
        try:
            # Get title
            title = entry.get('title', '').strip()
            result_url = entry.get('link', "").strip()

            if not title or not result_url:
                return None
            
            # Get content (try various fields)
            content = None
            if hasattr(entry, 'content') and entry.content:
                content = entry.content[0].get('value', '')
            elif hasattr(entry, 'summary'):
                content = entry.get('summary', '')
            elif hasattr(entry, 'description'):
                content = entry.get('description', '')
            if content:
                content = self._strip_html(content)
                if not content:
                    content = None
            
            # Get published date
            published_at = None
            if hasattr(entry, 'published_parsed') and entry.published_parsed:
                published_at = datetime.fromtimestamp(time.mktime(entry.published_parsed))
            elif hasattr(entry, 'updated_parsed') and entry.updated_parsed:
                published_at = datetime.fromtimestamp(time.mktime(entry.updated_parsed))
            
            # Get author
            author = None
            if hasattr(entry, 'author'):
                author = entry.get('author', '').strip()
            elif hasattr(entry, 'authors') and entry.authors:
                author = entry.authors[0].get('name', '').strip()
            
            return FetchResult(
                title=title,
                result_url=result_url,
                source_url=source_url,
                content=content,
                published_at=published_at,
                author=author,
                raw_data={
                    'id': entry.get('id', ''),
                    'tags': [tag.get('term', '') for tag in entry.get('tags', [])]
                }
            )
            
        except Exception as e:
            logger.debug(f"Error parsing feed entry: {e}")
            return None

    def _strip_html(self, text: str) -> str:
        """Remove HTML tags and unescape entities from text."""
        stripped = re.sub(r"<[^>]+>", "", text)
        return unescape(stripped).strip()

