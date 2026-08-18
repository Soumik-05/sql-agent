"""
FastAPI wrapper around the SQL agent, exposing a /query endpoint so you
can test the agent via Postman/curl/browser instead of only the CLI.

Run:
    uvicorn api:app --reload

Then test with:
    curl -X POST http://127.0.0.1:8000/query -H "Content-Type: application/json" -d "{\"question\": \"What is the status of order number 3?\"}"

Or open http://127.0.0.1:8000/docs for interactive Swagger UI.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from erp_sql_agent.agent import get_cached_agent, ask
from erp_sql_agent.history import log_interaction
from erp_sql_agent.config import get_logger

logger = get_logger(__name__)

app = FastAPI(title="ERP Customer Query API", version="0.1.0")

_agent = None


@app.on_event("startup")
def startup_event():
    global _agent
    try:
        _agent = get_cached_agent()
        logger.info("Agent ready - API startup complete.")
    except Exception as e:
        logger.error("Failed to build agent at startup: %s", e)


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    question: str
    answer: str


@app.get("/")
def root():
    return {"status": "ok", "message": "ERP Customer Query API is running. POST to /query."}


@app.get("/health")
def health():
    return {"status": "ok", "agent_ready": _agent is not None}


@app.post("/query", response_model=QueryResponse)
def query(req: QueryRequest):
    if _agent is None:
        raise HTTPException(
            status_code=503,
            detail="Agent is not ready. Check server logs.",
        )

    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="`question` must not be empty.")

    answer = ask(_agent, req.question)
    log_interaction(req.question, answer)

    return QueryResponse(question=req.question, answer=answer)
