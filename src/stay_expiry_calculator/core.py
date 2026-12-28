"""Core date calculations for permitted-stay expiry."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum


class StayStatus(str, Enum):
    """Status of a permitted stay on a given date."""

    ACTIVE = "active"
    EXPIRES_TODAY = "expires_today"
    EXPIRED = "expired"
    NOT_STARTED = "not_started"


@dataclass(frozen=True)
class StayResult:
    """Result of a permitted-stay calculation."""

    entry_date: date
    allowed_days: int
    last_allowed_day: date
    as_of: date
    status: StayStatus
    days_remaining: int
    days_overdue: int
    reminder_dates: tuple[date, ...]

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable representation."""

        return {
            "entry_date": self.entry_date.isoformat(),
            "allowed_days": self.allowed_days,
            "last_allowed_day": self.last_allowed_day.isoformat(),
            "as_of": self.as_of.isoformat(),
            "status": self.status.value,
            "days_remaining": self.days_remaining,
            "days_overdue": self.days_overdue,
            "reminder_dates": [day.isoformat() for day in self.reminder_dates],
        }


def calculate_stay(
    entry_date: date,
    allowed_days: int,
    *,
    as_of: date | None = None,
    count_entry_day: bool = True,
    reminder_offsets: tuple[int, ...] = (30, 7, 1),
) -> StayResult:
    """Calculate the last permitted day and the current stay status.

    Args:
        entry_date: The date the traveller entered.
        allowed_days: Number of permitted days of stay.
        as_of: Date used to determine status. Defaults to today.
        count_entry_day: When true, the entry date is day 1 of the stay.
            When false, counting starts on the following day. Visa rules
            differ, so callers should choose the convention that matches
            the official record they are checking.
        reminder_offsets: Days before the last allowed day for reminders.

    Raises:
        ValueError: If ``allowed_days`` or a reminder offset is invalid.
    """

    if allowed_days <= 0:
        raise ValueError("allowed_days must be greater than zero")
    if any(offset < 0 for offset in reminder_offsets):
        raise ValueError("reminder offsets cannot be negative")

    current = as_of or date.today()
    offset = allowed_days - 1 if count_entry_day else allowed_days
    last_allowed_day = entry_date + timedelta(days=offset)

    if current < entry_date:
        status = StayStatus.NOT_STARTED
    elif current < last_allowed_day:
        status = StayStatus.ACTIVE
    elif current == last_allowed_day:
        status = StayStatus.EXPIRES_TODAY
    else:
        status = StayStatus.EXPIRED

    days_remaining = max((last_allowed_day - current).days, 0)
    days_overdue = max((current - last_allowed_day).days, 0)
    reminders = tuple(
        sorted(
            {
                last_allowed_day - timedelta(days=days_before)
                for days_before in reminder_offsets
                if last_allowed_day - timedelta(days=days_before) >= entry_date
            }
        )
    )

    return StayResult(
        entry_date=entry_date,
        allowed_days=allowed_days,
        last_allowed_day=last_allowed_day,
        as_of=current,
        status=status,
        days_remaining=days_remaining,
        days_overdue=days_overdue,
        reminder_dates=reminders,
    )
