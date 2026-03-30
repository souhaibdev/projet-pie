from datetime import datetime, time, timedelta


def parse_time_str(time_str: str) -> time:
    """Parse a time string in HH:MM format."""
    if not time_str:
        return None
    try:
        return datetime.strptime(time_str, "%H:%M").time()
    except ValueError:
        return None


def format_time(t: time) -> str:
    if not t:
        return ""
    return t.strftime("%H:%M")


def today_date_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def now_time_str() -> str:
    return datetime.now().strftime("%H:%M:%S")


def compute_worked_hours(entry_time_str: str, exit_time_str: str) -> int:
    """Compute worked hours as floor difference in hours."""
    try:
        entry = datetime.strptime(entry_time_str, "%H:%M:%S")
        exit = datetime.strptime(exit_time_str, "%H:%M:%S")
    except Exception:
        return 0

    delta: timedelta = exit - entry
    if delta.total_seconds() < 0:
        return 0
    return int(delta.total_seconds() // 3600)


def compute_delay_minutes(expected_start: str, entry_time_str: str) -> int:
    """Returns delay in minutes compared to expected start time."""
    exp = parse_time_str(expected_start)
    try:
        entry = datetime.strptime(entry_time_str, "%H:%M:%S").time()
    except Exception:
        return 0

    if not exp or not entry:
        return 0

    exp_dt = datetime.combine(datetime.today(), exp)
    entry_dt = datetime.combine(datetime.today(), entry)
    delta = entry_dt - exp_dt
    return max(0, int(delta.total_seconds() // 60))
