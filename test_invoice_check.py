import tempfile
import unittest
from pathlib import Path
from invoice_check import preview, units


class PreviewTests(unittest.TestCase):
    def test_split(self):
        p = preview("105", "5", 1)
        self.assertEqual((p["net"], p["tax"]), ("100.00", "5.00"))

    def test_rounding(self):
        self.assertEqual(preview("0.03", "20", 1)["net"], "0.03")
        self.assertEqual(preview("10", "0", 1)["tax"], "0.00")
        self.assertEqual(preview("100", "3", 1)["net"], "97.09")

    def test_balance(self):
        for cents in range(1, 500):
            for rate in ("0", "1.25", "7", "100"):
                p = preview(f"0.{cents:02}" if cents < 100 else f"{cents//100}.{cents%100:02}", rate, 1)
                self.assertEqual(units(p["net"]) + units(p["tax"]), cents)

    def test_invalid(self):
        for bad in ("-2", "1.001", "1e2", "NaN", "0", 1.5, ""):
            with self.assertRaises(ValueError):
                preview(bad, "5", 1)
        for rate, version in (("101", 1), ("1", 0), ("1", True)):
            with self.assertRaises(ValueError):
                preview("1", rate, version)

    def test_changes(self):
        base = preview("105", "5", 1)["fingerprint"]
        self.assertEqual(base, preview("105.00", "5.0", 1)["fingerprint"])
        for args in (("106", "5", 1), ("105", "6", 1), ("105", "5", 2)):
            self.assertNotEqual(base, preview(*args)["fingerprint"])

    def test_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample"
            path.write_bytes(b"demo")
            first = preview("105", "5", 1, path)["fingerprint"]
            path.write_bytes(b"edited")
            self.assertNotEqual(first, preview("105", "5", 1, path)["fingerprint"])
