"""CSV export and a small sqlite cache for reported rows."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

COLUMNS = ("date", "weekday", "iso_year", "iso_week", "iso_weekday", "day_of_year")


def write_csv(path, rows, columns=COLUMNS) -> Path:
    """Write rows to `path` and return the resolved target path."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(columns))
        writer.writeheader()
        for row in rows:
            writer.writerow({name: row[name] for name in columns})
    return target


def read_csv(path) -> list[dict[str, str]]:
    """Read a CSV file produced by `write_csv`."""
    with Path(path).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class Cache:
    """Store described rows keyed by ISO date."""

    def __init__(self, path):
        self.path = str(path)
        self._conn = sqlite3.connect(self.path)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS dates ("
            "date TEXT PRIMARY KEY, weekday TEXT NOT NULL, iso_week INTEGER NOT NULL)"
        )
        self._conn.commit()

    def put(self, row) -> None:
        """Insert or replace a single described row."""
        self._conn.execute(
            "INSERT OR REPLACE INTO dates (date, weekday, iso_week) VALUES (?, ?, ?)",
            (row["date"], row["weekday"], row["iso_week"]),
        )
        self._conn.commit()

    def get(self, date_text):
        """Return the stored summary for a date, or None when absent."""
        cursor = self._conn.execute(
            "SELECT date, weekday, iso_week FROM dates WHERE date = ?", (date_text,)
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return {"date": row[0], "weekday": row[1], "iso_week": row[2]}

    def close(self) -> None:
        self._conn.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.close()
        return False
