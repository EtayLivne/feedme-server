"""Database models for agentleman using SQLModel."""

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class NewsSource(SQLModel, table=True):
    """Represents a data source (RSS feed, GitHub repo, etc.)."""
    __tablename__ = "sources"
    
    name: str = Field(max_length=255, index=True)
    source_type: str = Field(max_length=50)  # rss, github, pypi, arxiv
    url: str = Field(max_length=512, primary_key=True, index=True)
    reputation_score: float = Field(default=1.0, ge=0.0, le=5.0)
    is_active: bool = Field(default=True)
    last_fetched: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    def __repr__(self) -> str:
        return f"<Source(name={self.name}, type={self.source_type})>"


class NewsItem(SQLModel, table=True):
    """Represents a news item/article/release."""
    __tablename__ = "items"
    
    source_id: str = Field(foreign_key="sources.url", index=True)
    
    # Core fields
    title: str = Field(max_length=512)
    url: str = Field(max_length=1024, primary_key=True, index=True)
    content: Optional[str] = Field(default=None, max_length=None)  # TEXT field
    summary: Optional[str] = Field(default=None, max_length=None)  # TEXT field
    
    # Metadata
    published_at: Optional[datetime] = Field(default=None, index=True)
    author: Optional[str] = Field(default=None)
    tags: Optional[str] = Field(default=None)  # JSON or comma-separated
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    
    # Content hash for deduplication
    content_hash: Optional[str] = Field(default=None, index=True)
    
    def __repr__(self) -> str:
        return f"<Item(title={self.title[:50]}, url={self.url})>"