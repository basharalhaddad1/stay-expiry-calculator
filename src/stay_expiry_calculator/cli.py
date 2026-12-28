"""Command-line interface for the stay expiry calculator."""

from __future__ import annotations

import argparse
import json
from datetime import date

from .core import calculate_stay


def _parse_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            f"invalid date {value!r}; expected YYYY-MM-DD"
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stay-expiry",
        description="Calculate the last permitted day of a visa stay.",
    )
    parser.add_argument(
        "--entry",
        required=True,
        type=_parse_date,
        help="entry date in YYYY-MM-DD format",
    )
    parser.add_argument(
        "--days",
        required=True,
        type=int,
        help="number of permitted stay days",
    )
    parser.add_argument(
        "--today",
        type=_parse_date,
        help="date to evaluate against (defaults to today)",
    )
    parser.add_argument(
        "--no-count-entry-day",
        action="store_true",
        help="start counting on the day after entry instead of the entry day",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print the result as JSON",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = calculate_stay(
            args.entry,
            args.days,
            as_of=args.today,
            count_entry_day=not args.no_count_entry_day,
        )
    except ValueError as exc:
        raise SystemExit(f"error: {exc}") from exc

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(f"Entry date:       {result.entry_date.isoformat()}")
        print(f"Allowed days:     {result.allowed_days}")
        print(f"Last allowed day: {result.last_allowed_day.isoformat()}")
        print(f"Status:           {result.status.value}")
        print(f"Days remaining:   {result.days_remaining}")
        print(f"Days overdue:     {result.days_overdue}")
        if result.reminder_dates:
            reminders = ", ".join(day.isoformat() for day in result.reminder_dates)
            print(f"Reminder dates:   {reminders}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
