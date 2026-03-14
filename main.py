"""FastAPI server for the FeedMe agent."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from agent import Agent
from agent_modes import get_agent_mode, AGENT_MODES


app = FastAPI(title="FeedMe Server", version="0.1.0")

# Store agents by mode (lazy initialization)
agents = {}


def get_agent(mode: str) -> Agent:
    """Get or create an agent for the specified mode."""
    if mode not in agents:
        agent_mode = get_agent_mode(mode)
        agents[mode] = Agent(
            model="Llama-3.1-8B-Instruct-Q5_K_M",
            tools=agent_mode.tools,
            system_prompt=agent_mode.system_prompt
        )
    return agents[mode]


class QueryRequest(BaseModel):
    """Request model for queries."""
    content: str
    mode: Optional[str] = "file_summarizer"  # Default mode


class QueryResponse(BaseModel):
    """Response model for queries."""
    content: str
    mode: str


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "feedme-server",
        "available_modes": list(AGENT_MODES.keys())
    }


@app.post("/api/v1/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query through the agent."""
    try:
        agent = get_agent(request.mode)
        response = agent.process_query(request.content)
        return QueryResponse(content=response, mode=request.mode)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
