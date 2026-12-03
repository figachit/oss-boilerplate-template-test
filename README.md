# oss-boilerplate

Template for new open source projects: a `main` + `next` contributor workflow
with automated releases. The Python app in `app/` is a dummy that stands in for
a real one.

> Fork contributions have not been tested yet. See [docs/TESTING.md](docs/TESTING.md).

## Commands

```bash
python -m app                 # run
scripts/lint.sh               # lint
scripts/test.sh               # test
scripts/build.sh 0.0.1        # build into dist/
```

## How releases work

| Branch | Holds | Release |
|--------|-------|---------|
| `next` | all feature and fix PRs | prerelease, started by hand: `gh workflow run release.yml --ref next` |
| `main` | stable code | automatic on every merge |

After every release from `main`, do the [back-merge](CONTRIBUTING.md#back-merge).

## Start a new project from this template

1. Click **Use this template** and leave **Include all branches** unticked:
   GitHub gives copied branches unrelated histories, so they could never be
   merged. The script creates `main` from `next`.
2. Run `scripts/setup-repo.sh OWNER/REPO` with an admin `gh` login. Settings,
   rulesets and labels are not copied by the template. Do any `MANUAL STEP` it
   prints.
3. Open the **Actions** tab. If a banner says workflows are disabled, enable
   them; otherwise pushes and pull requests may start nothing.
4. Replace the stack-specific parts: `scripts/lint.sh`, `scripts/test.sh`,
   `scripts/build.sh <version>` (writes into `dist/`),
   `.github/actions/setup/action.yml`, `app/`, `tests/`.
5. Update the project and command sections of `AGENTS.md`, `CONTRIBUTING.md`,
   this README, and the name in `LICENSE`.

Full tests and release builds run on Ubuntu, Windows and macOS. To use fewer,
set a repository variable, for example:
`gh variable set FULL_TEST_OS --body '["ubuntu-latest","windows-latest"]'`
(`gh variable delete FULL_TEST_OS` restores all three). A system left out gets no
release files.

`tests/test_repo_config.py` and `tests/test_setup_repo.py` check the workflow
files; keep or port them.

## License

[MIT](LICENSE)

Template check.
