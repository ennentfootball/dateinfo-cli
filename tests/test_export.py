"""Tests for CSV export and the sqlite cache."""

import tempfile
import unittest
from pathlib import Path

import dateinfo
import export


class CsvExportTests(unittest.TestCase):
    def test_round_trip_keeps_columns(self):
        rows = dateinfo.describe_range(dateinfo.parse_date("2024-02-29"), 2)
        with tempfile.TemporaryDirectory() as tmp:
            path = export.write_csv(Path(tmp) / "rows.csv", rows)
            loaded = export.read_csv(path)
        self.assertEqual(len(loaded), 2)
        self.assertEqual(loaded[0]["date"], "2024-02-29")
        self.assertEqual(loaded[1]["weekday"], "Friday")

    def test_parent_directory_created(self):
        rows = dateinfo.describe_range(dateinfo.parse_date("2024-01-01"), 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = export.write_csv(Path(tmp) / "nested" / "rows.csv", rows)
            self.assertTrue(path.exists())


class CacheTests(unittest.TestCase):
    def test_put_and_get(self):
        row = dateinfo.describe(dateinfo.parse_date("2024-03-01"))
        with tempfile.TemporaryDirectory() as tmp:
            with export.Cache(Path(tmp) / "cache.db") as cache:
                cache.put(row)
                stored = cache.get("2024-03-01")
                missing = cache.get("1999-01-01")
        self.assertEqual(stored["weekday"], "Friday")
        self.assertEqual(stored["iso_week"], 9)
        self.assertIsNone(missing)
