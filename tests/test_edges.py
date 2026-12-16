"""Edge cases for invalid input and empty exports."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import dateinfo
import export


class InvalidInputTests(unittest.TestCase):
    def test_impossible_date_exits_two(self):
        with self.assertRaises(SystemExit) as caught:
            dateinfo.main(["2024-02-30"])
        self.assertEqual(caught.exception.code, 2)

    def test_zero_range_exits_two(self):
        with self.assertRaises(SystemExit) as caught:
            dateinfo.main(["2024-01-01", "--range", "0"])
        self.assertEqual(caught.exception.code, 2)


class EmptyExportTests(unittest.TestCase):
    def test_header_only_csv(self):
        with TemporaryDirectory() as tmp:
            path = export.write_csv(Path(tmp) / "empty.csv", [])
            rows = export.read_csv(path)
        self.assertEqual(rows, [])
