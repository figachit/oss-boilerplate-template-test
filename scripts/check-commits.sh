#!/usr/bin/env bash
# Fail unless every non-merge commit in <range> is a Conventional Commit.
# Hotfixes reach main as merge commits, so each of their commits counts for the release.
set -euo pipefail
subjects=$(git log --no-merges --format=%s "${1:?usage: check-commits.sh <range>}")
pattern='^(feat|fix|perf|revert|docs|refactor|test|build|ci|chore|style)(\([^)]*\))?!?: [^A-Z ].*$'
bad=0
while IFS= read -r subject; do
  [[ -z $subject || $subject =~ $pattern ]] && continue
  echo "::error::Not a Conventional Commit: $subject"
  bad=1
done <<<"$subjects"
exit "$bad"
