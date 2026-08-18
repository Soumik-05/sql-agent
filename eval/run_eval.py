"""
Evaluation script: runs a set of question/expected-answer pairs through
the SQL agent and reports how many the agent got right.

This is a simple substring/keyword match, not exact-string match, since
the agent's phrasing varies (e.g. "480 units" vs "480"). It's not
perfect, but it's honest — it tells you roughly how reliable the agent
is, and flags exactly which questions failed so you can inspect them.

Usage:
    python eval/run_eval.py
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from erp_sql_agent.agent import get_cached_agent, ask
from erp_sql_agent.config import get_logger

logger = get_logger(__name__)

EVAL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eval_dataset.json")


def load_eval_set():
    with open(EVAL_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


import re


def _normalize(text: str) -> str:
    """Lowercase, unify dash characters, strip currency symbols/commas
    so formatting differences (e.g. "$28,700.00" vs "28700") don't
    cause false failures."""
    text = text.lower()
    text = text.replace("\u2013", "-").replace("\u2014", "-")  # en/em dash -> hyphen
    text = re.sub(r"[$,]", "", text)
    return text


def is_correct(expected_answer: str, actual_answer: str) -> bool:
    """
    Checks whether the expected answer's key facts appear in the agent's
    answer. Handles multi-part expected answers (comma-separated) by
    requiring every part to be present. Case-insensitive, and tolerant
    of currency formatting and dash-character differences.
    """
    actual_norm = _normalize(actual_answer)
    parts = [_normalize(p.strip()) for p in expected_answer.split(",")]
    return all(part in actual_norm for part in parts)


def run_eval():
    eval_set = load_eval_set()
    agent = get_cached_agent()

    results = []
    correct_count = 0

    for i, item in enumerate(eval_set, 1):
        question = item["question"]
        expected = item["expected_answer"]

        print(f"\n[{i}/{len(eval_set)}] {question}")
        actual = ask(agent, question)
        print(f"  Expected: {expected}")
        print(f"  Got:      {actual}")

        correct = is_correct(expected, actual)
        status = "PASS" if correct else "FAIL"
        print(f"  Result:   {status}")

        if correct:
            correct_count += 1

        results.append({
            "question": question,
            "expected": expected,
            "actual": actual,
            "correct": correct,
        })

    total = len(eval_set)
    accuracy = (correct_count / total) * 100 if total else 0

    print("\n" + "=" * 60)
    print(f"RESULTS: {correct_count}/{total} correct ({accuracy:.1f}% accuracy)")
    print("=" * 60)

    failed = [r for r in results if not r["correct"]]
    if failed:
        print(f"\n{len(failed)} failed question(s):")
        for r in failed:
            print(f"  - {r['question']}")
            print(f"    expected: {r['expected']} | got: {r['actual']}")

    return results, accuracy


if __name__ == "__main__":
    run_eval()