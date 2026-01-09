#!/bin/bash
# Launch Ulauncher from source with proper asset paths

cd "$(dirname "$0")"
export ULAUNCHER_SYSTEM_DATA_DIR="$PWD/data"
export PYTHONPATH="/usr/lib/python3/dist-packages:$PYTHONPATH"
exec "$PWD/.venv/bin/python3" -m ulauncher "$@"
