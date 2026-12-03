"""Tests for the command line entry point."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class MainTest(unittest.TestCase):
    def run_app(self, *args):
        """Run `python -m app` with args and return its trimmed output."""
        result = subprocess.run([sys.executable, "-m", "app", *args], cwd=ROOT,
                                capture_output=True, text=True)
        return result.stdout.strip()

    def test_name_option(self):
        self.assertEqual(self.run_app("--to", "Ada"), "Hi, Ada!")

    def test_default_greeting(self):
        self.assertEqual(self.run_app(), "Hi, World!")

    def test_shout_option(self):
        self.assertEqual(self.run_app("--to", "Ada", "--shout"), "HI, ADA!")
