import unittest
from datetime import date

from stay_expiry_calculator import StayStatus, calculate_stay


class CalculateStayTests(unittest.TestCase):
    def test_entry_day_counts_as_day_one_by_default(self) -> None:
        result = calculate_stay(
            date(2026, 12, 1), 90, as_of=date(2026, 12, 28)
        )
        self.assertEqual(result.last_allowed_day, date(2027, 2, 28))
        self.assertEqual(result.status, StayStatus.ACTIVE)
        self.assertEqual(result.days_remaining, 62)
        self.assertEqual(result.days_overdue, 0)

    def test_can_start_counting_after_entry_day(self) -> None:
        result = calculate_stay(
            date(2026, 12, 1),
            90,
            as_of=date(2026, 12, 28),
            count_entry_day=False,
        )
        self.assertEqual(result.last_allowed_day, date(2027, 3, 1))

    def test_expires_today(self) -> None:
        result = calculate_stay(date(2026, 1, 1), 30, as_of=date(2026, 1, 30))
        self.assertEqual(result.status, StayStatus.EXPIRES_TODAY)
        self.assertEqual(result.days_remaining, 0)

    def test_expired_counts_overdue_days(self) -> None:
        result = calculate_stay(date(2026, 1, 1), 30, as_of=date(2026, 2, 4))
        self.assertEqual(result.status, StayStatus.EXPIRED)
        self.assertEqual(result.days_overdue, 5)

    def test_future_entry_is_not_started(self) -> None:
        result = calculate_stay(date(2027, 1, 10), 30, as_of=date(2027, 1, 1))
        self.assertEqual(result.status, StayStatus.NOT_STARTED)

    def test_reminders_do_not_precede_entry(self) -> None:
        result = calculate_stay(date(2026, 1, 1), 10, as_of=date(2026, 1, 1))
        self.assertEqual(
            result.reminder_dates,
            (date(2026, 1, 3), date(2026, 1, 9)),
        )

    def test_rejects_non_positive_allowed_days(self) -> None:
        with self.assertRaises(ValueError):
            calculate_stay(date(2026, 1, 1), 0)

    def test_result_is_json_serializable(self) -> None:
        result = calculate_stay(date(2026, 1, 1), 30, as_of=date(2026, 1, 15))
        data = result.to_dict()
        self.assertEqual(data["status"], "active")
        self.assertEqual(data["last_allowed_day"], "2026-01-30")


if __name__ == "__main__":
    unittest.main()
