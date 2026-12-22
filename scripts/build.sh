#!/usr/bin/env bash
# Build the Lambda package into infra/app/build/package.
# The bot has no runtime dependencies, so the package is only the crypto_bot code.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/infra/app/build/package"

rm -rf "$OUT"
mkdir -p "$OUT"
cp -R "$ROOT/src/crypto_bot" "$OUT/"
find "$OUT" -name '__pycache__' -type d -prune -exec rm -rf {} +

echo "Built $OUT"
