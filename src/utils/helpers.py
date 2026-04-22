import pandas as pd
from datetime import datetime

def ms_to_datetime(ms):
    """Convert millisecond timestamp to datetime object."""
    return pd.to_datetime(ms, unit='ms')

def format_currency(amount, currency='USDT'):
    """Format currency for display."""
    return f"{amount:.2f} {currency}"

def calculate_percentage_change(old_value, new_value):
    """Calculate percentage change between two values."""
    if old_value == 0:
        return 0
    return ((new_value - old_value) / old_value) * 100
