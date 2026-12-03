# Contributing

Thanks for your interest! By participating you agree to follow our
[Code of Conduct](CODE_OF_CONDUCT.md). Security issues: do not open a public
issue; see [SECURITY.md](SECURITY.md).

## Quick rules

1. Fork the repo and branch from `next`.
2. Open your pull request against `next` (the default branch).
3. Write the PR title as a Conventional Commit, e.g. `feat(app): add farewell`.
4. Keep one logical change per PR.
5. Do not change version numbers or CHANGELOG.md. Releases are automated.

## Branches

| Branch     | Purpose                                      | Who targets it            |
|------------|----------------------------------------------|---------------------------|
| `next`     | Integration branch; source of alpha builds   | All feature and fix PRs   |
| `main`     | Latest stable, released code                 | Maintainers only          |
| `hotfix/*` | Urgent fix for the current stable release    | Only when a maintainer asks |

If your PR targets `main` by mistake, a check fails; change the base to `next`.

## Development setup

Python 3, no dependencies.

```bash
python -m app       # run
scripts/lint.sh     # lint
scripts/test.sh     # test
```

## Pull request title

Every PR is squash-merged. The title becomes the commit in history, decides the
next version and appears in the release notes.

Format: `<type>(<optional scope>)<optional !>: <description>`, description
starting lowercase, no trailing period.

| Type | Use for | Release |
|------|---------|---------|
| `feat` | new user-facing feature | minor |
| `fix` | bug fix | patch |
| `perf` | performance improvement | patch |
| `revert` | reverting a change | patch, see below |
| `docs`, `refactor`, `test`, `build`, `ci`, `chore`, `style` | everything else | none |

Reverts release a patch only if the title is `revert: <description>` without a
scope and the PR description contains the line `This reverts commit <sha>.`

Breaking changes: add `!` (e.g. `feat(config)!: rename settings file`) and end
the PR description with a paragraph starting with the words "BREAKING CHANGE"
and a colon, explaining the migration.

## After you open a PR

1. A maintainer approves the first CI run for external contributors.
2. Title, lint, unit and guard checks run.
3. A maintainer may add the `run-full-tests` label to test on every configured operating system.
4. The PR is squash-merged into `next` and ships in the next prerelease, later in
   a stable release.

AI tools are welcome; you are responsible for every line you submit. Agents must
follow [AGENTS.md](AGENTS.md). By contributing you agree your work is licensed
under the [MIT license](LICENSE).

---

# Maintainer guide

| Pull request | Merge with |
|--------------|------------|
| Topic branch -> `next` | **Squash and merge** |
| Release `next` -> `main` | **Create a merge commit** (the only option on `main`) |
| Hotfix -> `main` | **Create a merge commit** (the only option on `main`) |
| Back-merge -> `next` | **Create a merge commit** (GitHub also offers squash: do not use it) |

## Releasing

`next` releases by hand; `main` releases automatically. Versions come from the
commit titles, and nothing is published without a `feat`, `fix`, `perf` or
breaking change since the last release.

| You need | Do this | You get |
|----------|---------|---------|
| Testers to try recent work | Run the release on `next` | pre-release `X.Y.Z-alpha.N` |
| Everything on `next` shipped as stable | PR `next` -> `main` titled `chore: release X.Y.Z`, **merge commit** | stable `X.Y.Z` |
| An urgent fix without the unreleased work | `hotfix/<topic>` from `main`, PR to `main` with a `fix:` title, **merge commit** | stable patch |

To delay a stable release, leave the release PR open. After every stable release
or hotfix, do the [back-merge](#back-merge). Hotfixes work only after 1.0.0
exists; until then everything goes to `next`. Every commit in a hotfix must be a
Conventional Commit, because each one reaches `main`; the `guard` check enforces it.

### Run a pre-release

- Terminal: `gh workflow run release.yml --ref next`
- Browser: **Actions** -> **release** -> **Run workflow** -> branch `next`

The run tests on every configured system, calculates the version, builds, attests the
files, then creates the tag and the GitHub release.

### If a release run fails

Rerun the failed jobs from the run page. A release on `main` can also be started
by hand: `gh workflow run release.yml --ref main`.

### Release tool versions

`release.yml` pins `semantic-release` and its add-ons to major versions.
Dependabot does not update these pins; raise them together by hand and try a
pre-release. An unpinned preset has already broken a release once.

## Back-merge

**When:** after every release or hotfix on `main`. The release run's summary
reminds you.

**Why:** the stable tag sits on `main`. Until `main` is merged into `next`,
`next` cannot see it and computes wrong versions; hotfixes are also missing there.

**How:**

```bash
gh pr create --base next --head main \
  --title "chore: back-merge main into next" --body "Back-merge after release."
gh pr merge <number> --merge      # after checks pass
```

Always **Create a merge commit**. Never squash or rebase: that drops the link to
the tag.

### If it conflicts

Do not resolve on `main`. Use a sync branch:

```bash
git fetch origin
git switch -c sync/main-to-next-$(git rev-parse --short origin/main) origin/main
git merge origin/next             # resolve conflicts, then: git commit
git push -u origin HEAD
gh pr create --base next --title "chore: back-merge main into next" \
  --body "Back-merge with conflicts resolved."
```

Merge it with a merge commit. Close the conflicting `main` -> `next` PR if GitHub
has not already marked it as merged.

### If it was skipped or squashed

Do the back-merge now, with a merge commit, before the next prerelease. After a
squashed one, `main`'s commits are still missing from `next`: open the
`main` -> `next` PR again, or use the sync branch steps above if it conflicts.
Check the result with the next prerelease's version number.

### Future idea: automate with a GitHub App

A bot could back-merge after each release and open a PR only on conflicts:

1. Create a GitHub App with *Contents* and *Pull requests* write access.
2. Install it on the repo; store its ID as a variable and its private key as a secret.
3. Add the app to the bypass list of the `protect-next` ruleset (and teach
   `scripts/setup-repo.sh` to keep it there).
4. Replace the `back-merge-reminder` job in `release.yml` with a job that uses
   `actions/create-github-app-token` and pushes the merge.
