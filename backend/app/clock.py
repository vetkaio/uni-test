from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

CAFE_ZONE = ZoneInfo("Europe/Moscow")


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None, microsecond=0)


def today() -> date:
    return datetime.now(CAFE_ZONE).date()


def day_of(moment: datetime) -> date:
    return moment.replace(tzinfo=UTC).astimezone(CAFE_ZONE).date()


def cafe_moment(day: date, hour: int, minute: int) -> datetime:
    local = datetime.combine(day, time(hour, minute), CAFE_ZONE)
    return local.astimezone(UTC).replace(tzinfo=None)


def day_bounds(day: date) -> tuple[datetime, datetime]:
    return cafe_moment(day, 0, 0), cafe_moment(day + timedelta(days=1), 0, 0)


def iso(moment: datetime) -> str:
    return moment.replace(tzinfo=UTC).isoformat().replace("+00:00", "Z")


def days_between(first: date, last: date) -> list[date]:
    return [first + timedelta(days=offset) for offset in range((last - first).days + 1)]
