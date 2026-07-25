"""Tests for date parsing, ranges, and CLI output."""

import contextlib
import datetime as dt
import io
import json
import unittest

import dateinfo


class ParseDateTests(unittest.TestCase):
    def test_accepts_iso_date(self):
        self.assertEqual(dateinfo.parse_date("2024-02-29"), dt.date(2024, 2, 29))

    def test_rejects_non_iso_text(self):
        with self.assertRaises(ValueError):
            dateinfo.parse_date("29/02/2024")

    def test_rejects_impossible_day(self):
        with self.assertRaises(ValueError):
            dateinfo.parse_date("2024-02-30")


class DateRangeTests(unittest.TestCase):
    def test_range_spans_month_boundary(self):
        days = dateinfo.date_range(dt.date(2024, 2, 27), 4)
        self.assertEqual(len(days), 4)
        self.assertEqual(days[-1], dt.date(2024, 3, 1))

    def test_range_rejects_zero(self):
        with self.assertRaises(ValueError):
            dateinfo.date_range(dt.date(2024, 1, 1), 0)


class DescribeTests(unittest.TestCase):
    def test_leap_day_is_week_nine(self):
        row = dateinfo.describe(dt.date(2024, 2, 29))
        self.assertEqual(row["weekday"], "Thursday")
        self.assertEqual(row["iso_week"], 9)
        self.assertEqual(row["day_of_year"], 60)

    def test_sunday_reports_seven(self):
        row = dateinfo.describe(dt.date(2023, 12, 31))
        self.assertEqual(row["iso_weekday"], 7)
        self.assertEqual(row["iso_year"], 2023)


class MainTests(unittest.TestCase):
    def test_json_output_round_trips(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = dateinfo.main(["2024-02-29", "--format", "json"])
        self.assertEqual(code, 0)
        rows = json.loads(buffer.getvalue())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["weekday"], "Thursday")

    def test_range_produces_one_line_per_day(self):
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            dateinfo.main(["2024-02-27", "--range", "4"])
        lines = [line for line in buffer.getvalue().splitlines() if line.strip()]
        self.assertEqual(len(lines), 6)
