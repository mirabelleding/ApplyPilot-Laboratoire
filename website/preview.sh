#!/usr/bin/env bash

set -euo pipefail

cd "$(dirname "$0")/.."

PORT="${1:-8000}"
URL="http://localhost:${PORT}"

# Regenerate documentation
rm -rf build/website
uv run --no-project --script website/build.py

# Start local server
python -m http.server "$PORT" \
    --bind 127.0.0.1 \
    --directory build/website &

SERVER_PID=$!
trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

# Open browser once server is ready
for ((i = 0; i < 50; i++)); do
    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
        exit 1
    fi

    if curl --silent --fail "$URL" >/dev/null; then
        open "$URL"
        break
    fi

    sleep 0.1
done

wait "$SERVER_PID"