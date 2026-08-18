"""
Entry point for the ERP SQL Agent.

Usage:
    python main.py --build-db          # (re)build the dummy database
    python main.py                     # run sample questions through the agent
    python main.py --ask "your question here"
    python main.py --history           # show past questions/answers
"""

import argparse
import sys

from erp_sql_agent.database import build_database
from erp_sql_agent.agent import get_cached_agent, ask
from erp_sql_agent.sample_questions import SAMPLE_QUESTIONS
from erp_sql_agent.history import log_interaction, load_history
from erp_sql_agent.config import get_logger

logger = get_logger(__name__)


def main():
    parser = argparse.ArgumentParser(description="ERP SQL Agent")
    parser.add_argument(
        "--build-db", action="store_true", help="Rebuild the dummy ERP database"
    )
    parser.add_argument(
        "--ask", type=str, default=None, help="Ask a single question and exit"
    )
    parser.add_argument(
        "--history", action="store_true", help="Print all past question/answer records"
    )
    args = parser.parse_args()

    if args.build_db:
        try:
            path = build_database()
        except Exception as e:
            logger.error("Failed to build database: %s", e)
            sys.exit(1)
        print(f"Database built at {path}")
        return

    if args.history:
        records = load_history()
        if not records:
            print("No history yet — ask a question first.")
            return
        for r in records:
            print(f"\n[{r['timestamp']}]")
            print(f"Q: {r['question']}")
            print(f"A: {r['answer']}")
        return

    try:
        agent = get_cached_agent()
    except Exception as e:
        logger.error("Failed to start agent: %s", e)
        sys.exit(1)

    if args.ask:
        print(f"\nQ: {args.ask}")
        answer = ask(agent, args.ask)
        print(f"A: {answer}")
        log_interaction(args.ask, answer)
        return

    for question in SAMPLE_QUESTIONS:
        print("\n" + "=" * 60)
        print(f"Q: {question}")
        answer = ask(agent, question)
        print(f"A: {answer}")
        log_interaction(question, answer)


if __name__ == "__main__":
    main()