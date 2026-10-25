from datetime import datetime, UTC

from sqlalchemy import DateTime
from sqlalchemy.types import TypeDecorator


class UtcDateTime(TypeDecorator):
    """DateTime in UTC that is always read back timezone-aware.

    SQLite returns DateTime(timezone=True) without tzinfo, PostgreSQL returns it with tzinfo:
    this type makes both the same. A naive value is rejected on write, so local time
    cannot get into the database as UTC."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect) -> datetime | None:
        if value is None:
            return None

        if value.tzinfo is None:
            raise ValueError(f'Naive datetime {value} cannot be stored, pass a timezone-aware one.')

        return value.astimezone(UTC)

    def process_result_value(self, value: datetime | None, dialect) -> datetime | None:
        if value is None:
            return None

        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)

        return value.astimezone(UTC)
