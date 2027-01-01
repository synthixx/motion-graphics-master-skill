import csv, importlib.util, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("taste_dataset_audit", ROOT / "scripts/taste_dataset_audit.py")
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class TasteDatasetAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "metrics.csv"

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rows, fields=("file", "platform", "format", "views", "saves", "shares", "avg_watch_pct", "follows")):
        with self.path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    def test_groups_platform_and_format_separately(self):
        self.write([
            {"file":"a.mp4","platform":"IG","format":"Reel","views":"100"},
            {"file":"b.mp4","platform":"IG","format":"Story","views":"200"},
            {"file":"c.mp4","platform":"YT","format":"Short","views":"300"},
        ])
        result = mod.audit(self.path)
        self.assertEqual(len(result["groups"]), 3)
        self.assertEqual(result["usable_rows"], 3)

    def test_missing_metrics_and_duplicates_are_reported(self):
        self.write([
            {"file":"a.mp4","platform":"IG","format":"Reel","views":"100"},
            {"file":"a.mp4","platform":"IG","format":"Reel","views":""},
        ])
        result = mod.audit(self.path)
        self.assertEqual(result["total_rows"], 2)
        self.assertEqual(len(result["duplicate_file_rows"]), 1)
        self.assertEqual(result["groups"][0]["metrics"]["views"]["missing"], 1)

    def test_invalid_metric_is_missing_not_zero(self):
        self.write([{"file":"a.mp4","platform":"IG","format":"Reel","views":"bad"}])
        metric = mod.audit(self.path)["groups"][0]["metrics"]["views"]
        self.assertIsNone(metric["median"])
        self.assertEqual(metric["missing"], 1)

    def test_outlier_flag_does_not_remove_row(self):
        self.write([{"file":str(i)+".mp4","platform":"IG","format":"Reel","views":str(v)}
                    for i,v in enumerate([10,11,12,13,14,10000])])
        group = mod.audit(self.path)["groups"][0]
        self.assertEqual(group["videos"], 6)
        self.assertTrue(any(item["file"] == "5.mp4" for item in group["outlier_flags"]))

    def test_missing_required_header_fails(self):
        self.write([], fields=("file","views"))
        with self.assertRaises(ValueError):
            mod.audit(self.path)

    def test_report_rejects_causal_claims(self):
        self.write([{"file":"a.mp4","platform":"IG","format":"Reel"}])
        report = mod.audit(self.path)
        self.assertTrue(any("caused" in item for item in report["limitations"]))


if __name__ == "__main__":
    unittest.main()
