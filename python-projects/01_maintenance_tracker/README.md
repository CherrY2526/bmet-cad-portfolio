# Medical Equipment Maintenance Tracker

[Read the one-page project report](01_Maintenance_Tracker_Report.pdf).

A command-line scheduling tool for fictional clinical engineering assets.

## Run the demonstration

```bash
python3 maintenance_tracker.py --as-of 2026-12-28
```

Expected result: 1 overdue asset, 2 due soon, 3 scheduled.

## Export a report

```bash
python3 maintenance_tracker.py --as-of 2026-12-28 --export maintenance_schedule.csv
```

Use `--input your_equipment.csv` to load a different CSV. Use `--warning-days 60` to change the due-soon window. If `--as-of` is omitted, the current date is used. CSV columns: asset_id, device, department, last_service (YYYY-MM-DD), interval_days.

## Test

```bash
python3 -m unittest -v
```

The tool calculates planning dates from fictional input intervals, not manufacturer-directed maintenance schedules. It does not authorize equipment use.
