"""
Data analysis engine – computes enterprise KPIs and returns DataFrames/values
for dashboard visualisation.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any

def compute_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Calculate key performance indicators from a parsed log DataFrame.
    Returns a dictionary of metrics.
    """
    total = len(df)
    errors = int((df["level"] == "ERROR").sum())
    warnings = int((df["level"] == "WARNING").sum())
    infos = int((df["level"] == "INFO").sum())
    critical = int((df["severity_score"] == 4).sum())
    error_rate = (errors / total * 100) if total else 0
    warning_rate = (warnings / total * 100) if total else 0
    unique_devices = df["device"].dropna().nunique() if "device" in df.columns else 0

    # Most common message among errors/warnings
    issue_df = df[df["level"].isin(["ERROR", "WARNING", "CRITICAL"])]
    most_common_issue = issue_df["message"].value_counts().idxmax() if not issue_df.empty else "N/A"

    # Peak failure hour
    if not df.empty and "timestamp" in df:
        error_df = df[df["level"].isin(["ERROR", "CRITICAL"])]
        if not error_df.empty:
            peak_hour = error_df["timestamp"].dt.hour.value_counts().idxmax()
        else:
            peak_hour = None
    else:
        peak_hour = None

    # Daily issue count
    if not df.empty:
        daily_issues = df[df["level"] != "INFO"].groupby("date").size()
        avg_daily = daily_issues.mean() if not daily_issues.empty else 0
    else:
        daily_issues = pd.Series(dtype=int)
        avg_daily = 0

    return {
        "total_logs": total,
        "errors": errors,
        "warnings": warnings,
        "infos": infos,
        "critical": critical,
        "error_rate": round(error_rate, 2),
        "warning_rate": round(warning_rate, 2),
        "unique_devices": unique_devices,
        "most_common_issue": most_common_issue,
        "peak_failure_hour": f"{peak_hour}:00" if peak_hour is not None else "N/A",
        "avg_daily_issues": round(avg_daily, 1),
    }

def get_error_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Error count over time (daily)."""
    error_df = df[df["level"].isin(["ERROR", "CRITICAL"])].copy()
    if error_df.empty:
        return pd.DataFrame(columns=["date", "error_count"])
    trend = error_df.groupby("date").size().reset_index(name="error_count")
    return trend

def get_level_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Count per log level."""
    s = df["level"].value_counts()
    return pd.DataFrame({"level": s.index, "count": s.values})

def top_issues(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Top N most frequent issue messages (ERROR/CRITICAL)."""
    issues = df[df["level"].isin(["ERROR", "CRITICAL"])]
    if issues.empty:
        return pd.DataFrame(columns=["message", "count"])
    s = issues["message"].value_counts().head(n)
    return pd.DataFrame({"message": s.index, "count": s.values})

def hourly_failures(df: pd.DataFrame) -> pd.DataFrame:
    """Failures (ERROR/CRITICAL) grouped by hour."""
    fail = df[df["level"].isin(["ERROR", "CRITICAL"])].copy()
    if fail.empty:
        return pd.DataFrame(columns=["hour", "count"])
    fail["hour"] = fail["timestamp"].dt.hour
    return fail.groupby("hour").size().reset_index(name="count")

def zone_failures(df: pd.DataFrame) -> pd.DataFrame:
    """Failures per zone."""
    fail = df[(df["level"].isin(["ERROR", "CRITICAL"])) & (df["zone"].notna())]
    if fail.empty:
        return pd.DataFrame(columns=["zone", "count"])
    return fail.groupby("zone").size().reset_index(name="count")

def device_failures(df: pd.DataFrame) -> pd.DataFrame:
    """Failures per device."""
    fail = df[(df["level"].isin(["ERROR", "CRITICAL"])) & (df["device"].notna())]
    if fail.empty:
        return pd.DataFrame(columns=["device", "count"])
    return fail.groupby("device").size().reset_index(name="count")

def daily_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Total log count per day."""
    if df.empty:
        return pd.DataFrame(columns=["date", "log_count"])
    return df.groupby("date").size().reset_index(name="log_count")