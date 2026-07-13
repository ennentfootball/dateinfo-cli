"""Date Info Reporter: weekday and ISO week details for a date range."""

from __future__ import annotations

import argparse
import datetime as dt
import json

from export import write_csv

WEEKDAY_NAMES = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)

FIELDS = ("date", "weekday", "iso_year", "iso_week", "iso_weekday", "day_of_year")


def parse_date(text: str) -> dt.date:
    """Parse an ISO date string such as 2024-02-29."""
    try:
        return dt.date.fromisoformat(text)
    except ValueError as exc:
        raise ValueError(f"invalid date {text!r}, expected YYYY-MM-DD") from exc


def date_range(start: dt.date, days: int) -> list[dt.date]:
    """Return `days` consecutive dates beginning at `start`."""
    if days < 1:
        raise ValueError("range must be a positive number of days")
    return [start + dt.timedelta(days=offset) for offset in range(days)]


def describe(day: dt.date) -> dict[str, object]:
    """Describe one date using ISO calendar values."""
    iso = day.isocalendar()
    return {
        "date": day.isoformat(),
        "weekday": WEEKDAY_NAMES[day.weekday()],
        "iso_year": iso.year,
        "iso_week": iso.week,
        "iso_weekday": iso.weekday,
        "day_of_year": day.timetuple().tm_yday,
    }


def describe_range(start: dt.date, days: int) -> list[dict[str, object]]:
    """Describe every date in the range starting at `start`."""
    return [describe(day) for day in date_range(start, days)]


def format_text(rows: list[dict[str, object]]) -> str:
    """Render rows as a fixed width table."""
    header = "date        weekday    iso_year  week  dow"
    lines = [header, "-" * len(header)]
    for row in rows:
        lines.append(
            f"{row['date']}  {row['weekday']:<9}  {row['iso_year']:<8}  "
            f"{row['iso_week']:>4}  {row['iso_weekday']:>3}"
        )
    return "\n".join(lines)


def format_json(rows: list[dict[str, object]]) -> str:
    """Render rows as indented JSON."""
    return json.dumps(rows, indent=2)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dateinfo",
        description="Report weekday and ISO week details for dates in a range.",
    )
    parser.add_argument("start", help="start date in YYYY-MM-DD form")
    parser.add_argument(
        "--range",
        dest="days",
        type=int,
        default=1,
        metavar="N",
        help="number of consecutive days to report (default: 1)",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="output format (default: text)",
    )
    parser.add_argument(
        "--csv",
        metavar="PATH",
        help="also write the reported rows to a CSV file",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        start = parse_date(args.start)
        rows = describe_range(start, args.days)
    except ValueError as exc:
        parser.error(str(exc))
        raise
    if args.csv:
        write_csv(args.csv, rows)
    if args.format == "json":
        print(format_json(rows))
    else:
        print(format_text(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
