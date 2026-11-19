#!/bin/sh
# Build the SF Symbol generator and run it (macOS only: it uses CoreGraphics to outline strokes).
set -e
REPO="$(cd "$(dirname "$0")/.." && pwd)"
BIN="${TMPDIR:-/tmp}/opal-make-symbols"
swiftc -O "$REPO"/tools/symbols/*.swift -o "$BIN"
"$BIN" "$REPO"
