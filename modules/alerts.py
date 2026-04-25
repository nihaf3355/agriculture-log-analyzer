"""
Alert engine – evaluates thresholds and triggers alerts.
Returns alert messages and a summary for the UI.
"""

import pandas as pd
from typing import List, Dict

def check_alerts(df: pd.DataFrame,
                 error_threshold: int = 5,
                 time_window_hours: int = 1,
                 max_sensor_outages: int = 2) -> List[Dict]:
    """
    Check logs against defined thresholds.
    Returns a list of alert dictionaries with 'message' and 'severity'.
    """
    alerts = []
    if df.empty:
        return alerts

    # Time window for recent logs (last N hours)
    now = df["timestamp"].max() if not df.empty else pd.Timestamp.now()
    recent = df[df["timestamp"] >= now - pd.Timedelta(hours=time_window_hours)]

    # 1. Error count threshold
    error_count = (recent["level"] == "ERROR").sum()
    if error_count > error_threshold:
        alerts.append({
            "message": f"High error count ({error_count}) in the last {time_window_hours} hour(s).",
            "severity": "critical"
        })

    # 2. Critical logs detected
    critical_count = (recent["severity_score"] == 4).sum()
    if critical_count > 0:
        alerts.append({
            "message": f"{critical_count} CRITICAL log(s) detected recently.",
            "severity": "critical"
        })

    # 3. Pump failure spike (keyword 'pump' in message)
    pump_fails = recent[recent["message"].str.contains("pump", case=False, na=False)]
    if len(pump_fails) > 0:
        alerts.append({
            "message": f"Pump failure spike: {len(pump_fails)} pump-related issue(s).",
            "severity": "warning"
        })

    # 4. Sensor outage repeats (keyword 'sensor' and 'delayed' or 'offline')
    sensor_issues = recent[
        recent["message"].str.contains("sensor", case=False, na=False) &
        (recent["message"].str.contains("delayed|offline", case=False, na=False))
    ]
    if len(sensor_issues) >= max_sensor_outages:
        alerts.append({
            "message": f"Repeated sensor outages: {len(sensor_issues)} occurrences.",
            "severity": "warning"
        })

    # 5. Weather station offline
    weather_off = recent[
        (recent["device"].str.contains("WS", na=False)) |
        (recent["message"].str.contains("weather station offline", case=False, na=False))
    ]
    if not weather_off.empty:
        alerts.append({
            "message": "Weather station offline or connection lost.",
            "severity": "critical"
        })

    return alerts

def alert_summary(alerts: List[Dict]) -> pd.DataFrame:
    """Convert alert list to DataFrame for display."""
    if not alerts:
        return pd.DataFrame(columns=["Message", "Severity"])
    return pd.DataFrame(alerts)