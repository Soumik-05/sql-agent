"""
Sample natural-language questions for smoke-testing the SQL agent.

The questions themselves live in sample_questions.json — edit that file
to add/remove test questions without touching any Python code.
"""

import json
import os

_JSON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_questions.json")


def load_sample_questions() -> list:
    with open(_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


SAMPLE_QUESTIONS = load_sample_questions()
