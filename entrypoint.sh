#!/bin/bash
set -e

# Start Xvfb virtual display in background (needed by noddy binary)
Xvfb :99 -screen 0 1024x768x24 &
export DISPLAY=:99

# Use non-interactive matplotlib backend
export MPLBACKEND=Agg

echo "Starting marimo on 0.0.0.0:7860..."
exec uv run marimo edit code/run_PyNoddyInversionThread_marimo.py \
    --host 0.0.0.0 \
    --port 7860
