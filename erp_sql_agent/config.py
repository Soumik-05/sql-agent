"""
Central configuration for the ERP SQL Agent.
All environment-dependent values live here so nothing else in the
codebase reads os.environ directly.
"""

import os
import logging
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@dataclass(frozen=True)
class Settings:
    db_path: str = os.path.join(BASE_DIR, "data", "erp.db")
    groq_api_key: str = os.environ.get("GROQ_API_KEY", "")
    groq_model: str = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
    temperature: float = float(os.environ.get("AGENT_TEMPERATURE", "0"))
    verbose: bool = os.environ.get("AGENT_VERBOSE", "false").lower() == "true"
    log_level: str = os.environ.get("LOG_LEVEL", "INFO").upper()

    def validate(self) -> None:
        if not self.groq_api_key:
            raise EnvironmentError(
                "GROQ_API_KEY not set. Get a free key at "
                "https://console.groq.com and set it via "
                "`export GROQ_API_KEY=...` or a .env file."
            )


settings = Settings()


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger. Call this instead of print() everywhere."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(getattr(logging, settings.log_level, logging.INFO))
    return logger
