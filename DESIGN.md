# FeedMe Server - Design Document

## Project Overview

FeedMe Server is an agentic Python server that processes topic-based queries by retrieving relevant web articles from a local database, fetching their content, and generating comprehensive digests using local LLMs via Ollama.

## Architecture

### High-Level Architecture

```
Client Request (Topic Query)
        ↓
    Agent Server
        ↓
   ┌────────────────┐
   │  Agent Core    │
   │  (Ollama LLM)  │
   └────────────────┘
        ↓
   ┌─────────────────────┐
   │    Tool Layer       │
   ├─────────┬───────────┤
   │ SQLite  │  Web      │
   │ Query   │  Fetcher  │
   │ Tool    │  Tool     │
   └─────────┴───────────┘
        ↓
    Digest Response
```

## Core Components

### 1. Agent Core
- **Responsibility**: Orchestrates the entire query processing pipeline
- **LLM Backend**: Ollama with llama.cpp
- **Functions**:
  - Parse incoming topic queries
  - Decide which tools to use and in what order
  - Synthesize information from multiple sources
  - Generate final digest

### 2. SQLite Query Tool
- **Responsibility**: Retrieve relevant article links from local database
- **Input**: Topic string
- **Output**: List of URLs with metadata (title, description, relevance score)
- **Operations**:
  - Full-text search on topics/tags
  - Semantic search (if embeddings are stored)
  - Return ranked results

### 3. Web Fetcher Tool
- **Responsibility**: Fetch and extract content from web pages
- **Input**: List of URLs
- **Output**: Cleaned article text/content
- **Operations**:
  - HTTP requests with proper headers/timeouts
  - HTML parsing and content extraction
  - Handle common web formats (articles, blogs, papers)
  - Error handling for unavailable pages

### 4. Digest Generator
- **Responsibility**: Synthesize information into coherent summary
- **Input**: Multiple article contents + original topic
- **Output**: Structured digest
- **Features**:
  - Key points extraction
  - Comparison/contrast of different sources
  - Citation of sources
  - Coherent narrative structure

## Data Flow

1. **Query Reception**
   ```
   POST /query
   Body: { "topic": "artificial intelligence in healthcare" }
   ```

2. **Link Discovery**
   - Agent invokes SQLite Query Tool
   - Tool searches database for relevant links
   - Returns top N results (e.g., 5-10 links)

3. **Content Fetching**
   - Agent invokes Web Fetcher Tool with discovered URLs
   - Tool fetches and extracts article content
   - Returns cleaned text content

4. **Digest Generation**
   - Agent processes all article contents
   - LLM synthesizes information across sources
   - Generates comprehensive, coherent summary

5. **Response**
   ```json
   {
     "topic": "artificial intelligence in healthcare",
     "digest": "...",
     "sources": [
       {"url": "...", "title": "..."},
       ...
     ],
     "generated_at": "2026-02-16T10:30:00Z"
   }
   ```

## Technical Stack

### Core Technologies
- **Language**: Python 3.11+
- **LLM Framework**: Ollama (local inference)
- **LLM Backend**: llama.cpp
- **LLM Hardware**: local NVIDIA GPU
- **Database**: SQLite
- **Web Framework**: FastAPI (for HTTP server)
- **Agent Framework**: LangChain or custom implementation

### Key Libraries
- `ollama`: Python client for Ollama
- `sqlite3`: Database access
- `httpx`: Async HTTP client for web fetching
- `beautifulsoup4` or `trafilatura`: Content extraction
- `pydantic`: Data validation and settings
- `uvicorn`: ASGI server

## API Design

### Endpoints

#### Query Endpoint
```
POST /api/v1/query
Content-Type: application/json

Request:
{
  "topic": "string",
  "max_sources": 10,  // optional, default: 5
  "detail_level": "brief|standard|comprehensive"  // optional
}

Response:
{
  "query_id": "uuid",
  "topic": "string",
  "digest": "string",
  "sources": [
    {
      "url": "string",
      "title": "string",
      "relevance_score": float
    }
  ],
  "metadata": {
    "sources_found": int,
    "sources_fetched": int,
    "generation_time_seconds": float,
    "model_used": "string"
  },
  "generated_at": "timestamp"
}
```

#### Health Check
```
GET /health

Response:
{
  "status": "healthy",
  "ollama_available": boolean,
  "database_accessible": boolean
}
```

## Database Schema

TBD

## Tool Interface Design

### Base Tool Class
```python
class Tool:
    name: str
    description: str
    
    async def execute(self, **kwargs) -> dict:
        """Execute the tool with given parameters"""
        pass
```

### SQLite Query Tool
```python
class SQLiteQueryTool(Tool):
    name = "search_articles"
    description = "Search local database for articles about a topic"
    
    async def execute(self, topic: str, limit: int = 5) -> dict:
        """
        Returns:
        {
            "results": [
                {"url": str, "title": str, "description": str, "score": float},
                ...
            ]
        }
        """
```

### Web Fetcher Tool
```python
class WebFetcherTool(Tool):
    name = "fetch_article"
    description = "Fetch and extract content from a web page"
    
    async def execute(self, urls: list[str]) -> dict:
        """
        Returns:
        {
            "articles": [
                {"url": str, "content": str, "success": bool, "error": str|None},
                ...
            ]
        }
        """
```

## Agent Prompt Design

### System Prompt
```
You are a research assistant that helps users understand technical topics by finding and synthesizing information from multiple web articles.

You have access to two tools:
1. search_articles(topic: str) - Search a local database for articles about a topic
2. fetch_article(urls: list[str]) - Fetch content from web pages

Your task:
1. Use search_articles to find relevant articles about the user's topic
2. Use fetch_article to get the content of the most relevant articles
3. Read and analyze the articles
4. Create a comprehensive digest that:
   - Summarizes key points from all sources
   - Gives some additional context and background
   - Asseses reliability of the information and remarks on it if it is unlikely to be entirely true
   - Cites sources appropriately
```

## Configuration

### config.yaml
```yaml
server:
  host: "0.0.0.0"
  port: 8000
  
ollama:
  base_url: "http://localhost:11434"
  model: "llama3.2"  # or other model
  temperature: 0.7
  max_tokens: 2048
  
database:
  path: "./data/articles.db"
  
fetcher:
  timeout: 30
  max_retries: 3
  user_agent: "FeedMe-Server/1.0"
  
agent:
  max_sources: 10
  default_sources: 5
  max_article_length: 10000  # characters per article
```

## Error Handling

### Error Scenarios
1. **Database unavailable**: Return 503 Service Unavailable
2. **Ollama not running**: Return 503 with specific error message
3. **No articles found**: Return response with empty sources array
4. **Web fetch failures**: Continue with successfully fetched articles
5. **LLM generation failure**: Return 500 with error details

## Future Enhancements (v2+)

TBD

## Development Roadmap

TBD

---

**Document Version**: 1.0  
**Last Updated**: February 16, 2026  
**Status**: Initial Design
