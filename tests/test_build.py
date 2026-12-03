"""Tests for scripts/build.sh."""
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class BuildTest(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(ROOT / "dist", ignore_errors=True)

    def build(self, version):
        """Run build.sh for version as a Linux runner would."""
        return subprocess.run(
            [shutil.which("bash"), "scripts/build.sh", version],
            cwd=ROOT, env={**os.environ, "RUNNER_OS": "Linux"},
            capture_output=True, text=True,
        )

    def test_build_stamps_version_without_touching_sources(self):
        self.assertEqual(self.build("1.2.0-alpha.3").returncode, 0)
        pyz = ROOT / "dist" / "oss-boilerplate-1.2.0-alpha.3-linux.pyz"
        out = subprocess.run([sys.executable, str(pyz), "--version"], capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "1.2.0-alpha.3")
        self.assertIn('"0.0.0-dev"', (ROOT / "app" / "version.py").read_text())

    def test_bad_versions_are_rejected(self):
        for bad in ("", "v1.0.0", "1.0.0.alpha.1", "01.0.0", "1.0.0-.", "1.0.0-alpha..1", "1.0.0-01"):
            shutil.rmtree(ROOT / "dist", ignore_errors=True)
            self.assertNotEqual(self.build(bad).returncode, 0, bad)
            self.assertEqual(list((ROOT / "dist").glob("*.pyz")), [], bad)

    def test_old_artifacts_are_removed(self):
        self.build("1.0.0")
        self.build("1.0.1")
        self.assertEqual([p.name for p in (ROOT / "dist").iterdir()],
                         ["oss-boilerplate-1.0.1-linux.pyz"])
