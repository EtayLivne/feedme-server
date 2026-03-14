# Ingestion Module - Stage 1

This document describes the Stage 1 implementation of the agentleman ingestion module.

## Overview

The ingestion module reads from RSS feeds and stores the data locally in SQLite. No vector store is implemented at this stage.

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌──────────┐
│ RSS Feeds   │────▶│  Adapters    │────▶│ Storage  │
└─────────────┘     └──────────────┘     └──────────┘
                           │                    │
                           ▼                    ▼
                    ┌──────────────┐     ┌──────────┐
                    │  FetchResult │     │ SQLite   │
                    └──────────────┘     └──────────┘
```

## Components

### 1. Configuration (`src/config.py`)
- Loads settings from `conf.yaml`
- Provides easy access to topics, sources, and limits

### 2. Database Models (`src/models.py`)
- **Source**: Represents data sources (RSS feeds)
- **Item**: Represents news items/articles
- **Feedback**: Stores user feedback (for future use)

### 3. Storage Layer (`src/storage.py`)
- Handles all database operations
- CRUD operations for sources and items
- Deduplication by URL

### 4. Source Adapters (`src/sources/`)
- **Base**: Abstract interface for all adapters
- **RSS**: Fetches and parses RSS/Atom feeds
- Future: GitHub, PyPI, arXiv adapters

### 5. Ingestion Pipeline (`src/ingest.py`)
- Orchestrates the ingestion process
- Fetches from all configured sources
- Stores items with deduplication
- Provides progress reporting

### 6. CLI (`src/cli.py`)
- `ainow init`: Initialize the database
- `ainow ingest`: Run ingestion from all sources
- `ainow list-items`: View recent items
- `ainow list-sources`: View all sources

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

## Usage

### 1. Initialize the database

```bash
ainow init
```

### 2. Run ingestion

```bash
ainow ingest
```

### 3. View results

```bash
# List recent items
ainow list-items --limit 20

# List sources
ainow list-sources
```

## Database Schema

### Sources Table
- `id`: Primary key
- `name`: Source name
- `source_type`: Type (rss, github, pypi, etc.)
- `url`: Source URL (unique)
- `reputation_score`: Weighting score
- `is_active`: Whether source is active
- `last_fetched`: Last fetch timestamp
- `created_at`: Creation timestamp

### Items Table
- `id`: Primary key
- `source_id`: Foreign key to sources
- `title`: Item title
- `url`: Item URL (unique)
- `content`: Full content/description
- `summary`: LLM-generated summary (future)
- `published_at`: Publication date
- `author`: Author name
- `tags`: Tags/categories (future)
- `relevance_score`: Ranking score (future)
- `is_processed`: Whether LLM has processed
- `is_included_in_digest`: Whether in weekly digest
- `content_hash`: SHA256 for deduplication
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

## File Structure

```
agentleman/
├── conf.yaml                 # Configuration
├── requirements.txt          # Dependencies
├── setup.py                  # Package setup
├── README_INGESTION.md      # This file
├── src/
│   ├── __init__.py
│   ├── config.py            # Configuration loader
│   ├── models.py            # Database models
│   ├── storage.py           # Storage layer
│   ├── ingest.py            # Ingestion pipeline
│   ├── cli.py               # CLI interface
│   └── sources/
│       ├── __init__.py
│       ├── base.py          # Base adapter
│       └── rss.py           # RSS adapter
└── data/
    └── agentleman.db        # SQLite database (created)
```

## Next Steps (Future Stages)

- [ ] Add GitHub releases adapter
- [ ] Add PyPI package adapter
- [ ] Add arXiv paper adapter
- [ ] Implement LLM summarization
- [ ] Add ranking/scoring
- [ ] Implement weekly digest generation
- [ ] Add vector store for semantic deduplication
- [ ] Add feedback mechanism
- [ ] Add scheduling (APScheduler/cron)

## Testing

To test the ingestion module:

```bash
# Initialize DB
ainow init

# Run ingestion
ainow ingest

# Check results
ainow list-sources
ainow list-items --limit 10
```

## Troubleshooting

### Feed Parse Errors
If you see warnings about feed parsing, the RSS feed may have minor format issues. The adapter will still extract what it can.

### No Items Added
- Check if the URLs in `conf.yaml` are correct
- Verify internet connectivity
- Items might already exist (deduplication by URL)

### Database Locked
If you get "database is locked" errors, make sure no other process is accessing the database.
