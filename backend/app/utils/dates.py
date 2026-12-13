from datetime import datetime, timezone


def utc(value):
    """Normalize aware timestamps to a sortable, fixed-precision UTC string."""
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError('Provide date and time with a timezone')
    return value.astimezone(timezone.utc).isoformat(timespec='microseconds')


def now():
    return utc(datetime.now(timezone.utc))
