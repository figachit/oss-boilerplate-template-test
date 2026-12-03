"""Tests for scripts/check-commits.sh, which lints hotfix commit messages."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "check-commits.sh"


@unittest.skipIf(sys.platform == "win32", "the check runs on Ubuntu runners")
class CheckCommitsTest(unittest.TestCase):
    def check(self, *subjects):
        """Commit subjects on top of a base commit and lint that range."""
        with tempfile.TemporaryDirectory() as tmp:
            def git(*args):
                subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@invalid",
                                "-c", "commit.gpgsign=false", *args],
                               cwd=tmp, check=True, capture_output=True)
            git("init", "-q")
            git("commit", "-q", "--allow-empty", "-m", "base")
            git("tag", "base")
            for subject in subjects:
                git("commit", "-q", "--allow-empty", "-m", subject)
            return subprocess.run([shutil.which("bash"), str(SCRIPT), "base..HEAD"],
                                  cwd=tmp, capture_output=True, text=True)

    def test_conventional_commits_pass(self):
        result = self.check("fix: stop the crash", "test(app)!: cover the crash")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_any_bad_commit_fails_and_is_named(self):
        for bad in ("wip", "fix: Capital start", "feature: unknown type", "fix:no space"):
            result = self.check("fix: good one", bad)
            self.assertNotEqual(result.returncode, 0, bad)
            self.assertIn(bad, result.stdout)

    def test_bad_range_fails(self):
        result = subprocess.run([shutil.which("bash"), str(SCRIPT), "nope..HEAD"], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
