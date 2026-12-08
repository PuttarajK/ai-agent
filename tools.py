from datetime import datetime

def get_time() -> str:
    """Returns the current local date and time as text."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")