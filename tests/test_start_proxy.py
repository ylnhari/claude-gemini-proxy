"""Launcher input validation without starting LiteLLM or opening a socket."""

import argparse
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import start_proxy  # noqa: E402


class TestPortValidation(unittest.TestCase):
    def test_accepts_valid_port(self):
        self.assertEqual(start_proxy.valid_port("4000"), 4000)

    def test_rejects_non_numeric_port(self):
        with self.assertRaisesRegex(argparse.ArgumentTypeError, "integer"):
            start_proxy.valid_port("port")

    def test_rejects_zero_and_out_of_range_ports(self):
        for value in (0, 65536, -1):
            with self.subTest(value=value):
                with self.assertRaisesRegex(argparse.ArgumentTypeError, "between 1 and 65535"):
                    start_proxy.valid_port(value)


if __name__ == "__main__":
    unittest.main()
