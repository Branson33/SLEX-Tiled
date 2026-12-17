#!/usr/bin/env bash
# Install the pinned Linux build tool only in the disposable runner directory.
set -euo pipefail
: "${RUNNER_TEMP:?}" "${GITHUB_ENV:?}"
f="$RUNNER_TEMP/go1.26.12.linux-amd64.tar.gz"
curl --fail --silent --show-error --location --retry 3 --proto '=https' --max-time 180 https://go.dev/dl/go1.26.12.linux-amd64.tar.gz -o "$f"
echo "625e6b3f7170876645a980a9c5813c1bba8b3182ba2d06f002b8dcbb599b9f1f  $f" | sha256sum --check
tar -C "$RUNNER_TEMP" -xzf "$f"
echo "GO=$RUNNER_TEMP/go/bin/go" >> "$GITHUB_ENV"
echo "GOTOOLCHAIN=local" >> "$GITHUB_ENV"
