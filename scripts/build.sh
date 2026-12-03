#!/usr/bin/env bash
# Stack-specific: build.sh <version> writes release artifacts into an empty dist/.
set -euo pipefail
cd "$(dirname "$0")/.."
version=${1:-}
num='(0|[1-9][0-9]*)'
id='(0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)' # one prerelease identifier
semver="^$num\.$num\.$num(-$id(\.$id)*)?$"
if ! [[ $version =~ $semver ]]; then
  echo "usage: build.sh <semver, e.g. 1.2.0-alpha.3>; got '$version'" >&2
  exit 1
fi
PY=$(command -v python || command -v python3)
os=$(echo "${RUNNER_OS:-local}" | tr '[:upper:]' '[:lower:]')
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
cp -R app "$stage/app"
find "$stage" -name __pycache__ -prune -exec rm -rf {} +
printf 'VERSION = "%s"\n' "$version" > "$stage/app/version.py"
rm -rf dist
mkdir dist
"$PY" -m zipapp "$stage" -m app.__main__:main -o "dist/oss-boilerplate-$version-$os.pyz"
