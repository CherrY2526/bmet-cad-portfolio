# Demonstration results

The following results are from the Python programs run with fictional records on the fixed review date of December 28, 2026. Reports and source code are available in each project folder.

## 01 — Maintenance Tracker

```bash
python3 maintenance_tracker.py --as-of 2026-12-28
```

| Asset | Device | Next due | Days remaining | Status |
|---|---|---|---:|---|
| BM-103 | ECG recorder | 2026-11-28 | -30 | Overdue |
| BM-101 | Infusion pump | 2026-12-28 | 0 | Due soon |
| BM-105 | Ultrasound unit | 2027-01-20 | 23 | Due soon |
| BM-102 | Patient monitor | 2027-02-11 | 45 | Scheduled |
| BM-106 | Exam light | 2027-03-01 | 63 | Scheduled |
| BM-104 | Portable suction unit | 2027-04-13 | 106 | Scheduled |

Result: 1 overdue, 2 due soon, 3 scheduled.

## 02 — Electrical Measurement Calculator

```bash
python3 electrical_calculator.py circuit --volts 5 --milliamps 10 --reference-ohms 510
python3 electrical_calculator.py current --microamps 125
```

| Calculated result | Value |
|---|---:|
| Resistance | 500 ohms |
| Power | 0.05 W |
| Difference from reference resistance | 1.96% |
| 125 microamperes in milliamperes | 0.125 mA |
| 125 microamperes in amperes | 0.000125 A |

These are simulated arithmetic results, not equipment safety measurements.

## 03 — Biomedical Equipment Management System

In a temporary SQLite database initialized on December 28, 2026, the program registered a seventh fictional device (BM-107, training pulse oximeter), opened an inspection order, and closed the existing preventive work order for infusion pump BM-101.

| Metric | Before | After |
|---|---:|---:|
| Registered assets | 6 | 7 |
| Overdue preventive maintenance records | 1 | 0 |
| Due in the next 30 days (including today) | 3 | 3 |
| Open work orders | 2 | 2 |

The infusion pump's simulated last-service date was updated to December 28, 2026, with its next planning date set to June 26, 2027. The exported CSV contained seven asset rows and a header.

The local app does not certify devices for clinical use.

## Automated tests

| Project | Passed |
|---|---:|
| Maintenance tracker | 3 |
| Electrical calculator | 3 |
| Equipment manager | 5 |
| **Total** | **11** |
