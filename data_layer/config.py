"""Configuration management for agentleman using Pydantic."""

from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field, field_validator


class SourcesConfig(BaseModel):
    """Configuration for data sources."""
    rss: dict[str, str] = Field(default_factory=dict, description="RSS/Atom feed URLs")

class LimitsConfig(BaseModel):
    """Configuration for item limits."""
    per_source_per_week: int = Field(default=5, ge=1, description="Max items per source per week")
    max_weekly_items: int = Field(default=50, ge=1, description="Max total items per week")


class LLMConfig(BaseModel):
    """Configuration for LLM provider."""
    provider: str = Field(default="openai", description="LLM provider (openai, anthropic, etc.)")
    model: str = Field(default="gpt-4o-mini", description="Model name")
    max_tokens_per_day: int = Field(default=8000, ge=0, description="Daily token budget")
    api_key: Optional[str] = Field(default=None, description="API key (or use environment variable)")


class Config(BaseModel):
    """Main configuration model with validation."""
    
    topics: list[str] = Field(default_factory=list, description="Topics of interest")
    sources: SourcesConfig = Field(default_factory=SourcesConfig, description="Data sources")
    ingest_schedule: str = Field(default="daily", description="Ingestion schedule")
    digest_schedule: str = Field(default="weekly", description="Digest schedule")
    limits: LimitsConfig = Field(default_factory=LimitsConfig, description="Item limits")
    llm: LLMConfig = Field(default_factory=LLMConfig, description="LLM configuration")
    
    @field_validator('topics')
    @classmethod
    def validate_topics(cls, v: list[str]) -> list[str]:
        """Ensure topics are non-empty strings."""
        return [topic.strip() for topic in v if topic.strip()]
    
    @field_validator('ingest_schedule', 'digest_schedule')
    @classmethod
    def validate_schedule(cls, v: str) -> str:
        """Validate schedule values."""
        valid_schedules = ['hourly', 'daily', 'weekly']
        if v.lower() not in valid_schedules:
            raise ValueError(f"Schedule must be one of: {', '.join(valid_schedules)}")
        return v.lower()
    
    @classmethod
    def from_yaml(cls, config_path: str | Path = "conf.yaml") -> "Config":
        """Load configuration from YAML file."""
        path = Path(config_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")
        
        with open(path, 'r') as f:
            data = yaml.safe_load(f)
        
        return cls(**data)
    
    def to_yaml(self, config_path: str | Path = "conf.yaml") -> None:
        """Save configuration to YAML file."""
        path = Path(config_path)
        
        with open(path, 'w') as f:
            yaml.dump(
                self.model_dump(exclude_none=True),
                f,
                default_flow_style=False,
                sort_keys=False
            )
    
    @property
    def rss_sources(self) -> dict[str, str]:
        """Get RSS feed sources."""
        return self.sources.rss
