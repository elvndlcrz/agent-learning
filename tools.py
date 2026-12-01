from datetime import datetime
from zoneinfo import ZoneInfo

def get_current_time(timezone: str) -> str:
    now = datetime.now(ZoneInfo(timezone))
    return now.strftime("%Y-%m-%d %I:%M %p")