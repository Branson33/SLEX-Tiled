#!/usr/bin/env bash
# CI gives this step no repository-write token or signing credentials.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo"
: "${SLEX_STAGE:?Use a fresh absolute staging path}"
: "${SLEX_INPUT:?Provide an inspected source ZIP}"
export PYTHONDONTWRITEBYTECODE=1
bash Source/rebuild.sh "$SLEX_INPUT"
python3 -u -B Source/tiles/qa/live.py "$SLEX_STAGE" | tee "$SLEX_STAGE/character.log"
lab=$(sed -n 's/^Isolated QA directory //p' "$SLEX_STAGE/character.log" | head -1)
test -x "$lab/live"
python3 -u -B Source/tiles/qa/test_actions.py "$lab" | tee "$SLEX_STAGE/actions.log"
python3 -B Source/tiles/test_hooks.py
python3 -B Source/test_upstream.py
python3 -B Source/tiles/monster/test_auto13.py Source/Audit/art.json
python3 -B Source/tiles/test_item_updates.py
