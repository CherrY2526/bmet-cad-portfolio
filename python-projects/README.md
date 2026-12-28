# BMET Python Portfolio

Three software projects that apply Python to biomedical equipment technology: maintenance planning, electrical measurement arithmetic, and equipment/work-order management.

| Project | Level | What it demonstrates | Report |
|---|---|---|---|
| [01 — Medical Equipment Maintenance Tracker](01_maintenance_tracker/) | Minor | CSV processing, date arithmetic, input validation, scheduling | [One-page PDF](01_maintenance_tracker/01_Maintenance_Tracker_Report.pdf) |
| [02 — Electrical Measurement Calculator](02_electrical_calculator/) | Minor | Ohm's law, unit conversions, reference comparison, command-line input | [One-page PDF](02_electrical_calculator/02_Electrical_Calculator_Report.pdf) |
| [03 — Biomedical Equipment Management System](03_equipment_manager/) | Complex | SQLite, relational data, local browser interface, work-order workflows and CSV export | [One-page PDF](03_equipment_manager/03_Equipment_Management_System_Report.pdf) |

[See sample demonstration results](DEMO.md).

## Getting started

Requires Python 3.10 or newer. No third-party Python packages are required for these three projects. Clone or download the repository, then open the `python-projects` folder in a terminal.

Run each project from its own directory:

- **01:** `python3 maintenance_tracker.py --as-of 2026-12-28`
- **02:** `python3 electrical_calculator.py circuit --volts 5 --milliamps 10 --reference-ohms 510`
- **03:** `python3 manager.py`, then open `http://127.0.0.1:8000` in a browser.

Each project has a README, source code, one-page PDF report, and automated unit tests. From each project folder, run:

```bash
python3 -m unittest -v
```

All 11 included unit tests passed in the development workspace. Project 01 uses a fixed fictional dataset for repeatability. Project 03 creates a SQLite database with date-relative sample records on the first run.

## Scope and limitations

These are AI-assisted educational portfolio prototypes with fictional records, not validated clinical tools. No patient data, manufacturer service schedules, or actual device measurements are included. Do not use them to determine whether equipment is safe, ready for clinical service, or compliant with standards. Review, experiment with, and understand the source before describing the projects in interviews.

[Return to the full BMET portfolio](../README.md).
