"""
Utility functions used across the application.
- Log level normalisation
- Severity scoring
- Critical keyword detection
- Timestamp parsing helpers
"""

import re
import pandas as pd

LOG_LEVELS = {"INFO": 1, "WARNING": 2, "ERROR": 3, "CRITICAL": 4}

CRITICAL_KEYWORDS = [
    "failed", "offline", "timeout", "unavailable",
    "crash", "pressure low", "overheating", "exception"
]

def normalize_level(level: str) -> str:
    """Return uppercase, stripped log level or 'INFO' if unknown."""
    level = level.strip().upper()
    return level if level in LOG_LEVELS else "INFO"

def get_severity(level: str, message: str = "") -> int:
    """
    Map level to severity score 1-4.
    If a CRITICAL keyword is found in the message, force severity 4.
    """
    base = LOG_LEVELS.get(normalize_level(level), 1)
    if any(kw in message.lower() for kw in CRITICAL_KEYWORDS):
        return 4
    return base

def parse_timestamp(ts_str: str) -> pd.Timestamp | None:
    """Try to parse a timestamp string using common formats. Return NaT on failure."""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f",
                "%d/%m/%Y %H:%M:%S", "%Y/%m/%d %H:%M:%S"):
        try:
            return pd.to_datetime(ts_str, format=fmt)
        except ValueError:
            continue
    # Fallback to pandas' generic parser
    try:
        return pd.to_datetime(ts_str)
    except Exception:
        return None

def clean_line(line: str) -> str:
    """Strip excess whitespace and remove non-printable characters."""
    return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', line).strip()