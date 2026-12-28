# Stay Expiry Calculator

حاسبة صغيرة ومفتوحة المصدر لحساب آخر يوم مسموح به للإقامة بناءً على تاريخ
الدخول وعدد أيام الإقامة المسموحة، مع حالة الإقامة والأيام المتبقية أو
أيام التجاوز وتواريخ تذكير مقترحة.

A small open-source calculator for the last permitted day of a visa stay,
based on the entry date and the number of permitted days. It reports the
stay status, days remaining or overdue, and suggested reminder dates.

> **Important:** Visa counting rules differ between countries and visa
> types. This tool is a planning aid, not legal advice. Always verify the
> last permitted day against the official visa record or the issuing
> authority.
>
> **تنبيه:** تختلف طريقة احتساب أيام الإقامة بين الدول وأنواع التأشيرات.
> هذه الأداة للمساعدة في التخطيط فقط وليست استشارة قانونية، ويجب التحقق
> دائماً من السجل الرسمي للتأشيرة أو الجهة المصدرة لها.

## Features

- Calculates the last permitted day of stay.
- Supports both counting conventions:
  - entry day counts as day 1 (default), or
  - counting starts on the day after entry.
- Reports `not_started`, `active`, `expires_today`, or `expired` status.
- Reports days remaining and days overdue.
- Suggests reminder dates 30, 7, and 1 day before expiry.
- Provides a Python API, a command-line interface, and JSON output.
- No third-party dependencies.

## Quick start

Run it directly from a clone without installing:

```bash
PYTHONPATH=src python -m stay_expiry_calculator \
  --entry 2026-12-01 \
  --days 90 \
  --today 2026-12-28
```

Output:

```text
Entry date:       2026-12-01
Allowed days:     90
Last allowed day: 2027-02-28
Status:           active
Days remaining:   62
Days overdue:     0
Reminder dates:   2027-01-29, 2027-02-21, 2027-02-27
```

For JSON output, add `--json`.

If the official record starts counting on the day after entry, add
`--no-count-entry-day`.

## Python API

```python
from datetime import date

from stay_expiry_calculator import calculate_stay

result = calculate_stay(
    entry_date=date(2026, 12, 1),
    allowed_days=90,
    as_of=date(2026, 12, 28),
)

print(result.last_allowed_day)  # 2027-02-28
print(result.status)            # StayStatus.ACTIVE
print(result.days_remaining)    # 62
```

## Development

Run the test suite:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Roadmap

- Arabic and English CLI messages.
- Hijri date input and display.
- Calendar-file (`.ics`) reminder export.
- Multiple-entry stay tracking with cumulative days.
- A small web interface.

## Contributing

Issues and pull requests are welcome. Please include tests for behaviour
changes and explain the counting convention behind any date-related change.

## License

MIT © 2026 Bashar Alhaddad. See [LICENSE](LICENSE).
