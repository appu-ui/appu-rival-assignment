# utils.py

from datetime import datetime
from typing import Dict, Any

def format_timestamp(timestamp_str: str) -> str:
    """Format timestamp to standard ISO format."""
    dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
    return dt.isoformat() + 'Z'

def calculate_percentage(part: int, whole: int) -> float:
    """Calculate percentage safely."""
    if whole == 0:
        return 0.0
    return (part / whole) * 100

def get_severity_level(value: float, thresholds: Dict[str, float]) -> str:
    """Determine severity level based on thresholds."""
    if value > thresholds.get('critical', float('inf')):
        return 'critical'
    elif value > thresholds.get('high', float('inf')):
        return 'high'
    elif value > thresholds.get('medium', float('inf')):
        return 'medium'
    else:
        return 'low'

def format_cost_usd(amount: float) -> float:
    """Format cost to 4 decimal places."""
    return round(amount, 4)