import unittest
from datetime import date
from maintenance_tracker import schedule, read_equipment, SAMPLE_FILE


class MaintenanceTests(unittest.TestCase):
    def test_sample_schedule(self):
        result = schedule(read_equipment(SAMPLE_FILE), date(2026, 12, 28))
        self.assertEqual(len(result), 6)
        self.assertEqual(result[0]["asset_id"], "BM-103")
        self.assertEqual(result[0]["status"], "OVERDUE")
        self.assertEqual(sum(row["status"] == "DUE SOON" for row in result), 2)

    def test_due_today(self):
        rows = [("A", "Pump", "Lab", date(2026, 1, 1), 1)]
        self.assertEqual(schedule(rows, date(2026, 1, 2))[0]["status"], "DUE SOON")

    def test_future_service(self):
        with self.assertRaises(ValueError):
            schedule([("A", "Pump", "Lab", date(2026, 1, 2), 1)], date(2026, 1, 1))


if __name__ == "__main__":
    unittest.main()
