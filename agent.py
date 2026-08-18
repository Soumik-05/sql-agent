"""
Agent layer: builds the LangChain SQL agent (Groq LLM + SQLDatabaseToolkit)
and exposes a simple ask() function for querying it in natural language.

The agent is cached after first build (see get_cached_agent()) so repeated
questions in the same process don't pay the cost of reconnecting and
rebuilding the toolkit every time.
"""

from typing import Optional
from langchain_groq import ChatGroq
from langchain_community.agent_toolkits import create_sql_agent
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit

from .config import settings, get_logger
from .database import get_database

logger = get_logger(__name__)

_cached_agent = None


def build_agent(db_path: Optional[str] = None):
    """Construct and return a ready-to-use SQL agent (uncached)."""
    settings.validate()

    try:
        db = get_database(db_path)
    except FileNotFoundError:
        logger.error("Database not found — run `python main.py --build-db` first.")
        raise

    llm = ChatGroq(
        model=settings.groq_model,
        temperature=settings.temperature,
        api_key=settings.groq_api_key,
    )

    toolkit = SQLDatabaseToolkit(db=db, llm=llm)

    agent = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        verbose=settings.verbose,
        agent_type="openai-tools",
    )
    logger.info("SQL agent built (model=%s)", settings.groq_model)
    return agent


def get_cached_agent(db_path: Optional[str] = None, force_rebuild: bool = False):
    """Return a cached agent, building it once on first call."""
    global _cached_agent
    if _cached_agent is None or force_rebuild:
        _cached_agent = build_agent(db_path)
    return _cached_agent


def ask(agent, question: str) -> str:
    """Send a natural-language question to the agent, return its answer."""
    if not question or not question.strip():
        return "Please provide a non-empty question."

    try:
        result = agent.invoke({"input": question})
        return result["output"]
    except Exception as e:
        logger.error("Agent failed on question %r: %s", question, e)
        return (
            "Sorry, I couldn't answer that question due to an error: "
            f"{type(e).__name__}: {e}"
        )