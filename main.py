"""FastAPI server for the FeedMe agent."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agent import Agent
from tools import SecretFetcherTool


app = FastAPI(title="FeedMe Server", version="0.1.0")

# Initialize agent with tools using local GGUF model
secret_tool = SecretFetcherTool()
agent = Agent(model="Llama-3.1-8B-Instruct-Q5_K_M", tools=[secret_tool])


class QueryRequest(BaseModel):
    """Request model for queries."""
    content: str


class QueryResponse(BaseModel):
    """Response model for queries."""
    content: str


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "feedme-server"
    }


@app.post("/api/v1/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a user query through the agent."""
    try:
        response = agent.process_query(request.content)
        return QueryResponse(content=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
