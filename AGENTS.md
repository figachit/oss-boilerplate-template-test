# AGENTS.md

Instructions for AI coding agents. These rules are mandatory. If a request
conflicts with them, stop and ask. Humans: see CONTRIBUTING.md.

## Project

- Name: oss-boilerplate. Stack: Python 3, standard library only (dummy app).
- Layout: `app/`, `tests/`, `scripts/`, `.github/`.

## Commands

- Test: `scripts/test.sh`
- Lint: `scripts/lint.sh`
- Build: `scripts/build.sh <version>`

Run lint and tests before proposing a commit. Report failures; do not hide them.

## Branches (strict)

- Base work on `next`; topic branches are `<type>/<short-topic>`.
- Open pull requests against `next`.
- Never push to `main` or `next` directly. Never force-push shared branches.
- Never open a PR against `main` unless the user says "hotfix". Hotfix branches
  are `hotfix/<topic>`, start from `main` and contain only the minimal fix.
- Never merge, close or approve pull requests.
- After a release or hotfix on `main`, remind the user that a back-merge is
  pending (CONTRIBUTING.md, "Back-merge"). It must be a merge commit.

## Commits and PR titles

- Conventional Commits: `<type>(<scope>)<!>: <description>`.
- Types: feat, fix, perf, revert, docs, refactor, test, build, ci, chore, style.
- Imperative, starts lowercase, no trailing period, max 72 characters.
- Breaking change: `!` in the title and a paragraph starting "BREAKING CHANGE:"
  at the end of the PR description. Ask the user first.
- One logical change per PR.

## Never touch

- Versions come only from git tags created by CI. Do not edit version fields,
  `.releaserc.json` or CHANGELOG.md.
- Never create, move or delete tags or releases.

## CI and security

- Change `.github/workflows/` only when the task is about CI.
- Never add `pull_request_target`, comment-triggered builds, or `workflow_run`
  jobs that check out pull request code.
- Never print, request or commit secrets or signing files.

## Before you finish

- [ ] Branch based on `next` (or `main` for an explicit hotfix)
- [ ] Lint and tests pass
- [ ] Commit messages and PR title are Conventional Commits
- [ ] PR description says what changed, why and how it was tested
