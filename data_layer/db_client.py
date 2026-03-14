"""Storage layer for managing database operations."""

from datetime import datetime
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.sqlite import insert

from .models import NewsItem, NewsSource, SQLModel


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "agentleman.db"

class DBClientMetaClass(type):
    _instances = {}
    
    def __call__(cls, db_path: str = str(DEFAULT_DB_PATH), *args, **kwargs):
        # Create a key based on the db_path to support multiple instances per path
        key = (cls, db_path)
        if key not in cls._instances:
            cls._instances[key] = super(DBClientMetaClass, cls).__call__(db_path, *args, **kwargs)
        return cls._instances[key]


class DBClient(metaclass=DBClientMetaClass):    
    def __init__(self, db_path: str = str(DEFAULT_DB_PATH)):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{db_path}", echo=False)
    
        SQLModel.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine, expire_on_commit=False)
        self.session = self.SessionLocal()
    
    # Source operations
    def add_source_if_not_exists(self, source: NewsSource) -> NewsSource:
        # Check if source already exists
        stmt = select(NewsSource).where(NewsSource.url == source.url)
        existing = self.session.execute(stmt).scalar_one_or_none()
        
        if existing:
            return existing
        
        self.session.add(source)
        self.session.commit()
        return source
    
    def update_source_fetch_time(self, source_url: str) -> None:
        stmt = select(NewsSource).where(NewsSource.url == source_url)
        source = self.session.execute(stmt).scalar_one_or_none()
        if source:
            source.last_fetched = datetime.utcnow()
            self.session.commit()
    
    # Item operations
    def add_items(self, items: list[NewsItem]) -> int:
        """Persist items while ignoring duplicates based on URL."""
        if not items:
            return 0

        stmt = insert(NewsItem).values([i.model_dump(exclude_unset=True) for i in items])
        stmt = stmt.on_conflict_do_nothing(index_elements=['url'])

        result = self.session.execute(stmt)
        self.session.commit()
        return result.rowcount or 0
    
    def get_news_items_by_urls(self, urls: list[str]) -> list[NewsItem]:
        """Get multiple items by URLs in a single bulk query."""
        if not urls:
            return []
        stmt = select(NewsItem).where(NewsItem.url.in_(urls))
        return list(self.session.execute(stmt).scalars().all())
    
    def close(self) -> None:
        """Close the database session and dispose of the engine."""
        if self.session:
            self.session.close()
        if self.engine:
            self.engine.dispose()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
        return False
