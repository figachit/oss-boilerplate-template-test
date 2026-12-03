"""Tests for scripts/setup-repo.sh against a fake gh that records every call."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FAKE_GH = '''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
body = sys.stdin.read() if "--input" in args else ""
with open(os.environ["GH_LOG"], "a") as log:
    log.write(json.dumps({"args": args, "body": body}) + "\\n")
path = next((a for a in args if a.startswith("repos/")), "")
if path == "repos/o/r" and "-X" not in args and os.environ.get("UNREACHABLE"):
    sys.exit(1)
if "/compare/" in path and os.environ.get("UNRELATED"):
    sys.exit(1)
if "/git/ref/heads/" in path:
    branch = path.rsplit("/", 1)[1]
    if branch not in os.environ["BRANCHES"].split():
        sys.exit(1)
    print("sha-" + branch)
if path == "repos/o/r/rulesets" and "-X" not in args:
    name = args[args.index("--jq") + 1].split('"')[1]
    ids = json.loads(os.environ.get("RULESETS", "{}"))
    if name in ids:
        print(ids[name])
'''


@unittest.skipIf(sys.platform == "win32", "the setup script is run from Linux or macOS")
class SetupRepoTest(unittest.TestCase):
    def run_script(self, *args, branches="main next", **env):
        """Run setup-repo.sh with the fake gh first on PATH; return (result, calls)."""
        with tempfile.TemporaryDirectory() as tmp:
            gh = Path(tmp) / "gh"
            gh.write_text(FAKE_GH)
            gh.chmod(0o755)
            log = Path(tmp) / "log"
            log.touch()
            result = subprocess.run(
                [shutil.which("bash"), "scripts/setup-repo.sh", *args],
                cwd=ROOT, capture_output=True, text=True,
                env={**os.environ, "PATH": f"{tmp}{os.pathsep}{os.environ['PATH']}",
                     "GH_LOG": str(log), "BRANCHES": branches, **env},
            )
            return result, [json.loads(line) for line in log.read_text().splitlines()]

    @staticmethod
    def writes(calls):
        """Calls that change something."""
        return [c for c in calls if {"POST", "PUT", "PATCH"} & set(c["args"]) or c["args"][0] == "label"]

    def test_no_argument(self):
        result, calls = self.run_script()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, [])

    def test_unreachable_repo(self):
        result, calls = self.run_script("o/r", UNREACHABLE="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.writes(calls), [])

    def test_unrelated_branches(self):
        result, calls = self.run_script("o/r", UNRELATED="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("no common history", result.stderr)
        self.assertEqual(self.writes(calls), [])

    def test_creates_main_from_next(self):
        result, calls = self.run_script("o/r", branches="next")
        self.assertEqual(result.returncode, 0, result.stderr)
        post = next(c["args"] for c in calls if "repos/o/r/git/refs" in c["args"])
        self.assertIn("ref=refs/heads/main", post)
        self.assertIn("sha=sha-next", post)

    def test_rerun_updates_rulesets(self):
        result, calls = self.run_script("o/r", RULESETS='{"protect-main": 1, "protect-next": 2}')
        self.assertEqual(result.returncode, 0, result.stderr)
        targets = [(c["args"], c["body"]) for c in self.writes(calls) if c["body"]]
        paths = [a for args, _ in targets for a in args if "/rulesets" in a]
        self.assertEqual(paths, ["repos/o/r/rulesets/1", "repos/o/r/rulesets/2"])
        self.assertTrue(all("PUT" in args for args, _ in targets))

    def test_ruleset_content(self):
        result, calls = self.run_script("o/r")
        self.assertEqual(result.returncode, 0, result.stderr)
        sets = {s["name"]: s for s in (json.loads(c["body"]) for c in calls if c["body"])}
        base = ["pr-title", "lint", "unit", "guard"]
        expected = {"protect-main": base + ["branch-target", "full-tests-result"], "protect-next": base}
        self.assertEqual(set(sets), set(expected))
        for name, checks in expected.items():
            ruleset = sets[name]
            rules = {r["type"]: r.get("parameters", {}) for r in ruleset["rules"]}
            self.assertEqual(ruleset["bypass_actors"], [])
            self.assertEqual(ruleset["conditions"]["ref_name"]["include"], ["refs/heads/" + name.split("-")[1]])
            self.assertIn("deletion", rules)
            self.assertIn("non_fast_forward", rules)
            methods = ["merge"] if name == "protect-main" else ["merge", "squash"]
            self.assertEqual(rules["pull_request"]["allowed_merge_methods"], methods)
            self.assertEqual(rules["pull_request"]["required_approving_review_count"], 0)
            self.assertTrue(rules["pull_request"]["required_review_thread_resolution"])
            got = [c["context"] for c in rules["required_status_checks"]["required_status_checks"]]
            self.assertEqual(sorted(got), sorted(checks))

    def test_template_flag(self):
        _, plain = self.run_script("o/r")
        _, flagged = self.run_script("o/r", "--template")
        self.assertFalse(any("is_template=true" in c["args"] for c in plain))
        self.assertTrue(any("is_template=true" in c["args"] for c in flagged))
