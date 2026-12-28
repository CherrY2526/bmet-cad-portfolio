import tempfile
import unittest
from datetime import date
from pathlib import Path

from manager import initialize, inventory, work_orders, summarize, add_asset, open_order, close_order, csv_export, page


class ManagerTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.db = Path(self.folder.name) / "test.db"
        self.today = date(2026, 12, 28)
        initialize(self.db, today=self.today)

    def tearDown(self):
        self.folder.cleanup()

    def test_seed_dashboard(self):
        assets = inventory(self.db, self.today)
        self.assertEqual(summarize(assets, work_orders(self.db)),
                         {"Assets": 6, "Overdue PM": 1, "Due in 30 days": 3, "Open orders": 2})
        self.assertIn("Clinical Engineering Desk", page(self.db, "demo", today=self.today))
        self.assertIn(b"BM-101", csv_export(assets))

    def test_preventive_order_closure(self):
        order = next(o for o in work_orders(self.db) if o["work_type"] == "Preventive")
        close_order(self.db, order["id"], self.today)
        asset = next(a for a in inventory(self.db, self.today) if a["asset_id"] == "BM-101")
        self.assertEqual(asset["last_service"], "2026-12-28")
        self.assertEqual(asset["days_remaining"], 180)
        with self.assertRaises(ValueError):
            close_order(self.db, order["id"], self.today)

    def test_corrective_order_does_not_reset_pm(self):
        previous = next(a for a in inventory(self.db, self.today) if a["asset_id"] == "BM-102")["last_service"]
        order = next(o for o in work_orders(self.db) if o["work_type"] == "Corrective")
        close_order(self.db, order["id"], self.today)
        current = next(a for a in inventory(self.db, self.today) if a["asset_id"] == "BM-102")["last_service"]
        self.assertEqual(previous, current)

    def test_create_asset_and_order(self):
        add_asset(self.db, "BM-700", "Training device", "ICU", "2026-12-28", 60, self.today)
        order = open_order(self.db, "BM-700", "Inspection", "Routine", "Review training record", self.today)
        self.assertTrue(any(o["id"] == order for o in work_orders(self.db)))
        self.assertIn(b"BM-700", csv_export(inventory(self.db, self.today)))

    def test_validation_and_escaping(self):
        with self.assertRaises(ValueError):
            add_asset(self.db, "X", "Device", "ICU", "2027-01-01", 60, self.today)
        add_asset(self.db, "BM-701", "<script>alert(1)</script>", "ICU", "2026-12-28", 60, self.today)
        self.assertIn("&lt;script&gt;", page(self.db, "demo", today=self.today))
        self.assertNotIn("<script>alert(1)</script>", page(self.db, "demo", today=self.today))


if __name__ == "__main__":
    unittest.main()
