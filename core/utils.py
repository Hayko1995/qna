from datetime import datetime


def format_timestamp(ts: float) -> str:
    """Formats a float timestamp to 'day:month:year:hh:mm:sec:mil' format."""
    dt = datetime.fromtimestamp(ts)
    return dt.strftime("%d:%m:%Y:%H:%M:%S:%f")[:-3]
