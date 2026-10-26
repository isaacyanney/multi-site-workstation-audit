import sys
import unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from audit import audit, load

class AuditTests(unittest.TestCase):
    def test_sample_findings(self):
        rows = load(Path(__file__).resolve().parents[1] / "data" / "synthetic_inventory.csv")
        result = audit(rows, date(2026, 10, 26))
        self.assertEqual(result["assets"], 5)
        self.assertEqual(result["finding_counts"]["stale_check_in"], 1)
        self.assertEqual(result["finding_counts"]["duplicate_asset_id"], 1)
        self.assertEqual(result["finding_counts"]["assigned_without_owner"], 1)
    def test_future_date_and_retirement(self):
        row = {"asset_id":"A1","site":"West","assigned_to":"person","hostname":"PC1","os":"Windows 11","last_seen":"2026-10-27","status":"retired"}
        codes = [f["code"] for f in audit([row],date(2026,10,26))["findings"]]
        self.assertEqual(codes,["retired_with_owner","future_last_seen"])
    def test_invalid_threshold(self):
        with self.assertRaises(ValueError): audit([],date(2026,10,26),-1)

if __name__ == "__main__": unittest.main()
