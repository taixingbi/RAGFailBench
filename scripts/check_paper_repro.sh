#!/usr/bin/env bash
# Rebuild a published paper's tables in a throwaway copy and compare with the committed files.
# The paper folder in the working tree is never written.
#
#   scripts/check_paper_repro.sh [paper-folder]     (default: bigdata2026-ragfailbench)
#
# Text outputs (tables, reports, JSON) must be byte-identical. PDF/PNG figures embed timestamps
# and renderer details, so they are listed but do not fail the check.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PAPER="${1:-bigdata2026-ragfailbench}"
PY="$ROOT/.venv/bin/python"
TMP="$(mktemp -d "${TMPDIR:-/tmp}/paper-repro.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

git -C "$ROOT" archive HEAD "papers/$PAPER" | tar -x -C "$TMP"
mkdir -p "$TMP/committed"
git -C "$ROOT" archive HEAD "papers/$PAPER" | tar -x -C "$TMP/committed"

cd "$TMP/papers/$PAPER"
case "$PAPER" in
  bigdata2026-ragfailbench)
    "$PY" scripts/paper_tables.py >/dev/null
    "$PY" scripts/paper_stats.py >/dev/null
    "$PY" scripts/audit_tables.py >/dev/null
    "$PY" -m ragfailbench stability-report --seeds 42,123,2026 --output-dir reports/pilot_stability >/dev/null
    "$PY" -m ragfailbench validation-contribution --seeds 42,123,2026 --output-dir reports/pilot_stability >/dev/null
    ;;
  *)
    echo "no rebuild recipe for $PAPER" >&2
    exit 2
    ;;
esac

fail=0
while IFS= read -r line; do
  f="$(sed -E 's/^Files (.*) and .* differ$/\1/' <<<"$line")"
  case "$f" in
    *.pdf|*.png) echo "figure differs (timestamps/rendering, not a failure): ${f#"$TMP"/committed/}" ;;
    *) echo "DIFFERS: ${f#"$TMP"/committed/}"; fail=1 ;;
  esac
done < <(diff -rq -x __pycache__ "$TMP/committed/papers/$PAPER" "$TMP/papers/$PAPER" | grep '^Files ' || true)
new="$(diff -rq -x __pycache__ "$TMP/committed/papers/$PAPER" "$TMP/papers/$PAPER" | grep '^Only in' || true)"
if [ -n "$new" ]; then echo "$new"; fail=1; fi

if [ "$fail" -eq 0 ]; then
  echo "OK: all text outputs of $PAPER rebuild byte-identical (working tree untouched)"
else
  echo "FAIL: rebuilt outputs differ from the committed ones" >&2
fi
exit "$fail"
