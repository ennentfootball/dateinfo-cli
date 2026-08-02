# dateinfo-cli

Small command line helper that prints the weekday, ISO week, and day of year
for every date in a range. Handy when a CSV export only carries ISO
timestamps and you need the weekday next to each row.

python -m dateinfo 2024-02-29 --range 7

Pass `--format json` for machine readable output or `--csv rows.csv` to save
the same rows for a spreadsheet.

Run the tests with `python -m unittest discover -s tests`.
