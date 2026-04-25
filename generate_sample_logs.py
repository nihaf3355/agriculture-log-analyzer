"""
Generate a realistic sample log dataset (5000+ rows) for the agriculture system.
Run this once to create data/sample_logs.txt.
"""

import random
from datetime import datetime, timedelta

# Parameterised helpers
def random_date(start, end):
    delta = end - start
    random_second = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_second)

ZONES = ["field_A", "field_B", "field_C", "greenhouse_1", "greenhouse_2",
         "livestock_area", "orchard", "silo"]
DEVICES = ["WS01", "WS02", "SM01", "SM02", "PUMP01", "PUMP02",
           "DRONE1", "DRONE2", "FERT01", "TRACK01", "GW01"]
MESSAGES = {
    "INFO": [
        "Irrigation cycle started",
        "Soil moisture reading normal",
        "Temperature sensor check OK",
        "Drone mission completed",
        "Fertilizer dispenser activated",
        "Livestock tracker GPS sync",
        "Weather station data uploaded",
        "System health check passed",
        "Daily report generated",
        "Pump status normal",
        "Inventory check completed",
    ],
    "WARNING": [
        "Soil moisture sensor delayed",
        "Battery level low on device",
        "High temperature reading",
        "Drone signal weak",
        "Fertilizer level low",
        "Connectivity intermittent",
        "Pump cycle longer than expected",
        "Livestock tracker battery warning",
        "Weather station data lag",
        "Scheduled maintenance overdue",
    ],
    "ERROR": [
        "Pump pressure low",
        "Weather station offline",
        "Irrigation timeout",
        "Sensor reading failure",
        "Drone connection lost",
        "Fertilizer system empty",
        "Livestock tracker offline",
        "Gateway communication error",
        "Overheating detected",
        "Critical power fluctuation",
    ]
}
CRITICAL_APPEND = [
    " – immediate attention required",
    " – system shutdown imminent",
    " – critical failure",
]

def generate_logs(num_lines=5200):
    start_date = datetime(2026, 4, 20, 0, 0)
    end_date = datetime(2026, 4, 24, 23, 59)
    lines = []
    for i in range(num_lines):
        timestamp = random_date(start_date, end_date)
        ts_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")

        # Weighted level selection
        level = random.choices(
            ["INFO", "WARNING", "ERROR"],
            weights=[70, 20, 10],
            k=1
        )[0]

        msg = random.choice(MESSAGES[level])

        # Sometimes add critical suffix
        if level == "ERROR" and random.random() < 0.15:
            msg += random.choice(CRITICAL_APPEND)

        # Randomly add zone
        zone = random.choice(ZONES) if random.random() < 0.6 else None
        # Randomly add device
        device = random.choice(DEVICES) if random.random() < 0.7 else None

        line = f"{ts_str} {level} {msg}"
        if zone:
            line += f" zone={zone}"
        if device:
            line += f" device={device}"
        lines.append(line)

    # Ensure at least 5000 lines
    while len(lines) < 5000:
        lines.append(lines[-1])  # duplicate last if somehow short
    return "\n".join(lines)

if __name__ == "__main__":
    import os
    os.makedirs("data", exist_ok=True)
    content = generate_logs(5200)
    with open("data/sample_logs.txt", "w", encoding="utf-8") as f:
        f.write(content)
    print("Sample log file generated: data/sample_logs.txt")