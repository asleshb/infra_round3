import sys
import os

# Append project root to sys path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from config.thresholds import THRESHOLDS
def classify(asset_type, utilization):
    t = THRESHOLDS.get(asset_type)
    if not t:
        return "Unknown"

    if utilization < t["underuse"]:
        return "Underuse"
    elif utilization < t["normal"]:
        return "Normal"
    elif utilization <= t.get("congestion", t.get("warning", t.get("pressure", 100))):
        if "warning" in t:
            return "Warning"
        elif "pressure" in t:
            return "High Pressure"
        else:
            return "Congestion"
    else:
        return "Overload"
