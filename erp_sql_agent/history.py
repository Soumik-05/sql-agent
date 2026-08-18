"""
Query history: appends every question/answer pair to a JSON Lines file
(data/query_history.jsonl) so you can review past interactions later.

Each line is one JSON object: {"timestamp": ..., "question": ..., "answer": ...}
JSONL (not one big JSON array) is used so appending never requires
rewriting the whole file.
"""

import json
import os
from datetime import datetime, timezone
from typing import Optional

from .config import settings, get_logger

logger = get_logger(__name__)

HISTORY_PATH = os.path.join(os.path.dirname(settings.db_path), "query_history.jsonl")


def log_interaction(question: str, answer: str, history_path: Optional[str] = None) -> None:
    """Append one question/answer pair to the history file."""
    path = history_path or HISTORY_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "question": question,
        "answer": answer,
    }

    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError as e:
        # History logging should never break the main flow — just warn.
        logger.warning("Could not write to history file %s: %s", path, e)


def load_history(history_path: Optional[str] = None) -> list:
    """Return all logged question/answer records, oldest first."""
    path = history_path or HISTORY_PATH
    if not os.path.exists(path):
        return []

    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records