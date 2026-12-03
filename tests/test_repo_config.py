"""Guards on repository configuration that GitHub would otherwise only check late."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"


class RepoConfigTest(unittest.TestCase):
    def test_no_privileged_triggers(self):
        files = list(WORKFLOWS.glob("*.yml"))
        self.assertGreaterEqual(len(files), 4)
        for f in files:
            self.assertNotRegex(f.read_text(), r"pull_request_target|issue_comment|workflow_run", f.name)

    def test_release_tools_are_pinned(self):
        text = (WORKFLOWS / "release.yml").read_text(encoding="utf-8")
        packages = re.findall(r"-p (\S+)", text)
        # Preset 10 needs a newer changelog writer than semantic-release 25 ships.
        self.assertEqual(sorted(set(packages)), ["@semantic-release/exec@7",
                         "conventional-changelog-conventionalcommits@9", "semantic-release@25"])
        self.assertEqual(len(packages), 6)

    def test_os_list_is_a_repo_variable_in_tests_and_build(self):
        expr = """os: ${{ fromJSON(vars.FULL_TEST_OS || '["ubuntu-latest","windows-latest","macos-latest"]') }}"""
        for name in ("full-tests.yml", "release.yml"):
            self.assertIn(expr, (WORKFLOWS / name).read_text(encoding="utf-8"), name)

    def test_matrix_has_one_summary_check(self):
        text = (WORKFLOWS / "full-tests.yml").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?s)full-tests-result:\s+needs: full-tests\s+if: always\(\)")

    def test_title_pattern(self):
        self.assertIn("subjectPattern: ^(?![A-Z]).+$", (WORKFLOWS / "pr.yml").read_text(encoding="utf-8"))

    def test_release_branches(self):
        cfg = json.loads((ROOT / ".releaserc.json").read_text())
        self.assertEqual(cfg["branches"], ["main", {"name": "next", "prerelease": "alpha"}])

    def test_shell_scripts_keep_lf_on_windows(self):
        self.assertIn("*.sh text eol=lf", (ROOT / ".gitattributes").read_text())

    def test_claude_md_only_imports_agents(self):
        self.assertEqual((ROOT / "CLAUDE.md").read_text().strip(), "@AGENTS.md")

    def test_pr_template_cannot_trigger_major(self):
        text = (ROOT / ".github/pull_request_template.md").read_text()
        self.assertNotRegex(text, r"(?m)^\s*BREAKING[ -]CHANGE")
