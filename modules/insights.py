"""
Root cause insights – rule‑based suggestions for common issues.
"""

def get_insight(message: str) -> str:
    """Return a possible root cause suggestion based on the log message."""
    msg_lower = message.lower()

    if "pump pressure low" in msg_lower:
        return "Pipe blockage / Motor issue"
    if "weather station offline" in msg_lower:
        return "Power / Network issue"
    if "sensor delayed" in msg_lower:
        return "Weak signal / Low battery"
    if "temperature high" in msg_lower:
        return "Cooling system failure"
    if "irrigation timeout" in msg_lower:
        return "Controller / Network delay"
    if "drone" in msg_lower and ("failure" in msg_lower or "error" in msg_lower):
        return "GPS signal loss / Battery depleted"
    if "fertilizer" in msg_lower and ("low" in msg_lower or "empty" in msg_lower):
        return "Tank empty / Flow sensor fault"
    if "connectivity" in msg_lower or "connection" in msg_lower:
        return "Network outage / Firewall block"
    if "timeout" in msg_lower:
        return "High latency / Server overload"
    if "overheating" in msg_lower:
        return "Ventilation failure / Fan malfunction"
    return "General inspection required"