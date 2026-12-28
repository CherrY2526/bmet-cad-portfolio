"""Preventive maintenance planning for fictional biomedical equipment."""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

SAMPLE_FILE = Path(__file__).with_name("equipment.csv")
FIELDS = ("asset_id", "device", "department", "last_service", "interval_days")


def read_equipment(path):
    with open(path, newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        if not set(FIELDS).issubset(reader.fieldnames or []):
            raise ValueError("CSV is missing required columns.")
        rows = []
        seen = set()
        for line, row in enumerate(reader, 2):
            try:
                asset_id = row["asset_id"].strip()
                device = row["device"].strip()
                department = row["department"].strip()
                last_service = date.fromisoformat(row["last_service"])
                interval = int(row["interval_days"])
                if not asset_id or not device or not department or asset_id in seen:
                    raise ValueError("Blank field or duplicate asset ID.")
                if not 1 <= interval <= 3650:
                    raise ValueError("Interval must be 1–3650 days.")
                seen.add(asset_id)
                rows.append((asset_id, device, department, last_service, interval))
            except (ValueError, TypeError, AttributeError) as error:
                raise ValueError(f"Row {line}: {error}") from error
        return rows


def schedule(equipment, as_of, warning_days=30):
    results = []
    for asset_id, device, department, last_service, interval in equipment:
        if last_service > as_of:
            raise ValueError(f"{asset_id}: service date is after the review date.")
        due = last_service + timedelta(days=interval)
        remaining = (due - as_of).days
        status = "OVERDUE" if remaining < 0 else "DUE SOON" if remaining <= warning_days else "SCHEDULED"
        results.append(dict(asset_id=asset_id, device=device, department=department,
                            next_due=due.isoformat(), days_remaining=remaining, status=status))
    return sorted(results, key=lambda item: (item["days_remaining"], item["asset_id"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SAMPLE_FILE)
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    parser.add_argument("--warning-days", type=int, default=30)
    parser.add_argument("--export", type=Path)
    args = parser.parse_args()
    if args.warning_days < 0:
        parser.error("Warning days cannot be negative.")
    try:
        results = schedule(read_equipment(args.input), args.as_of, args.warning_days)
        print(f"Maintenance review date: {args.as_of}")
        print(f"{'Asset':<10} {'Device':<27} {'Department':<15} {'Next due':<12} {'Days':>5}  Status")
        print("-" * 89)
        for item in results:
            print(f"{item['asset_id']:<10} {item['device']:<27} {item['department']:<15} "
                  f"{item['next_due']:<12} {item['days_remaining']:>5}  {item['status']}")
        for status in ("OVERDUE", "DUE SOON", "SCHEDULED"):
            print(f"{status}: {sum(item['status'] == status for item in results)}")
        if args.export:
            with args.export.open("w", newline="", encoding="utf-8") as sink:
                writer = csv.DictWriter(sink, fieldnames=["asset_id", "device", "department", "next_due", "days_remaining", "status"])
                writer.writeheader()
                writer.writerows(results)
            print(f"Exported: {args.export}")
    except (OSError, ValueError, OverflowError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    main()
