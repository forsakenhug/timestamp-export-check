import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("timestamp_export_check.py")
BASE = "2024-01-02 03:04:05.1234567 +05:30"


class TimestampTests(unittest.TestCase):
    def run_case(self, a, b, expected, *options):
        proc = subprocess.run([sys.executable, str(SCRIPT), *options, a, b],
                              text=True, capture_output=True, check=False)
        self.assertEqual(proc.returncode, expected, proc.stdout + proc.stderr)
        return proc.stderr

    def test_reported_loss(self):
        self.assertIn("offset presence", self.run_case(BASE, "2024-01-02 03:04:05.123456", 1))

    def test_seventh_digit_with_offset(self):
        self.assertIn("instant changed", self.run_case(BASE, "2024-01-02 03:04:05.123456 +05:30", 1))

    def test_seventh_digit_without_offset(self):
        self.assertIn("fractional seconds", self.run_case("2024-01-02 03:04:05.1234567",
                                                        "2024-01-02 03:04:05.123456", 1))

    def test_equivalent_spellings(self):
        self.run_case(BASE, "2024-01-02T03:04:05.123456700+05:30", 0)

    def test_same_instant_different_offset(self):
        changed = "2024-01-01T21:34:05.1234567Z"
        self.assertIn("offset changed", self.run_case(BASE, changed, 1))
        self.run_case(BASE, changed, 0, "--allow-rezone")

    def test_rezone_does_not_allow_wrong_instant(self):
        self.run_case(BASE, "2024-01-02T03:04:05.1234567Z", 1, "--allow-rezone")

    def test_ninth_digit_on_negative_epoch(self):
        self.run_case("1969-12-31T23:59:59.999999998Z", "1969-12-31T23:59:59.999999999Z", 1)

    def test_bad_validation(self):
        for stamp in ("2024-02-30T03:04:05Z", "2024-01-02T03:04:05-00:00", "2024-01-02T03:04:05+25:00"):
            with self.subTest(stamp=stamp):
                self.run_case(BASE, stamp, 2)
