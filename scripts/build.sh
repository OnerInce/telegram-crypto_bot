#!/usr/bin/env bash
# Build the Lambda package for arm64 into infra/app/build/package.
# Dependencies are pinned with hashes (src/requirements.txt) and installed as
# binary wheels for the Lambda platform, whatever machine runs this script.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/infra/app/build/package"
PY="${PY:-python3}"

rm -rf "$OUT"
mkdir -p "$OUT"

"$PY" -m pip install \
  --quiet \
  --disable-pip-version-check \
  --require-hashes \
  --only-binary=:all: \
  --platform manylinux_2_28_aarch64 \
  --platform manylinux2014_aarch64 \
  --implementation cp \
  --python-version 3.15 \
  --target "$OUT" \
  -r "$ROOT/src/requirements.txt"

cp "$ROOT"/src/*.py "$OUT"/
rm -rf "$OUT/bin"
find "$OUT" -name '__pycache__' -type d -prune -exec rm -rf {} +

echo "Built $OUT"
