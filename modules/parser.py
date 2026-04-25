"""
Smart parsing engine using regex.
Converts raw log lines into structured DataFrames.
"""

import re
import pandas as pd
from modules.utils import clean_line, normalize_level, get_severity, parse_timestamp

# Main regex: captures timestamp, level, message, optional zone/device
LOG_PATTERN = re.compile(
    r"^(?P<timestamp>\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}(?:\.\d+)?)\s+"  # timestamp
    r"(?P<level>INFO|WARNING|ERROR|CRITICAL)\s+"                           # level
    r"(?P<message>.+?)(?:\s+zone=(?P<zone>\S+))?"                          # message, optional zone
    r"(?:\s+device=(?P<device>\S+))?$",                                    # optional device
    re.IGNORECASE
)

def parse_line(line: str) -> dict | None:
    """
    Attempt to parse a single log line.
    Returns a dict with parsed fields, or None if the line doesn't match.
    """
    line = clean_line(line)
    if not line:
        return None
    match = LOG_PATTERN.match(line)
    if not match:
        # fallback: try to extract at least timestamp, level, message
        simple = re.match(r"(\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2})\s+(INFO|WARNING|ERROR|CRITICAL)\s+(.*)", line, re.IGNORECASE)
        if simple:
            ts, lvl, msg = simple.groups()
            return {
                "timestamp": parse_timestamp(ts),
                "level": normalize_level(lvl),
                "message": msg.strip(),
                "zone": None,
                "device": None,
            }
        return None

    ts = parse_timestamp(match.group("timestamp"))
    if ts is None:
        return None

    level = normalize_level(match.group("level"))
    msg = match.group("message").strip()
    zone = match.group("zone") or None
    device = match.group("device") or None

    # Try to extract device from message if not already found
    if device is None:
        dev_match = re.search(r"device[=:]\s*(\S+)", msg, re.IGNORECASE)
        if dev_match:
            device = dev_match.group(1)

    return {
        "timestamp": ts,
        "level": level,
        "message": msg,
        "zone": zone,
        "device": device,
    }

def parse_logs(raw_text: str) -> pd.DataFrame:
    """
    Parse multi-line log text into a DataFrame.
    Columns: timestamp, date, time, level, message, zone, device, severity_score
    """
    records = []
    for line in raw_text.splitlines():
        parsed = parse_line(line)
        if parsed and parsed["timestamp"] is not None:
            parsed["severity_score"] = get_severity(parsed["level"], parsed["message"])
            records.append(parsed)

    df = pd.DataFrame(records)
    if df.empty:
        return pd.DataFrame(columns=[
            "timestamp", "date", "time", "level", "message",
            "zone", "device", "severity_score"
        ])

    df["date"] = df["timestamp"].dt.date
    df["time"] = df["timestamp"].dt.time
    # Reorder columns
    df = df[["timestamp", "date", "time", "level", "message",
             "zone", "device", "severity_score"]]
    return df

def read_file(file_path: str) -> str:
    """Read file content with encoding fallback."""
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            with open(file_path, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode file with any known encoding.")