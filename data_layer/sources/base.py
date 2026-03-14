"""Base classes for source adapters."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class FetchResult(BaseModel):
    """Represents a single fetched item from a source."""
    title: str = Field(..., min_length=1, description="Item title")
    result_url: str = Field(..., min_length=1, description="Item URL")
    source_url: str = Field(..., min_length=1, description="Source feed/page URL where this item was found")
    content: Optional[str] = Field(default=None, description="Full content or description")
    published_at: Optional[datetime] = Field(default=None, description="Publication timestamp")
    author: Optional[str] = Field(default=None, description="Author name")
    raw_data: Optional[dict] = Field(default=None, description="Store original data for debugging")
    
    model_config = {"frozen": False}

    def __str__(self) -> str:
        return f"FetchResult(title={self.title}, url={self.result_url}, source={self.source_url})"


class SourceAdapter(ABC):
    """Abstract base class for all source adapters."""
    
    @abstractmethod
    def fetch(self, source_url: str) -> list[FetchResult]:
        """
        Fetch items from the source.
        
        Args:
            source_url: The URL of the source to fetch from
            
        Returns:
            List of FetchResult objects
        """
        pass
    
    @property
    @abstractmethod
    def source_type(self) -> str:
        """Return the type of this source (e.g., 'rss', 'github', 'pypi')."""
        pass
