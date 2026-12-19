#!/usr/bin/env bash
# ==============================================================================
# Stop Script for Zerodha Video Ad-Code Audit Streamlit App
# ==============================================================================

PID_FILE="/tmp/streamlit_video_audit.pid"

if [ -f "$PID_FILE" ]; then
    PID="$(cat "$PID_FILE")"
    if kill -0 "$PID" 2>/dev/null; then
        echo "Stopping Streamlit Video Audit App (PID: $PID)..."
        kill "$PID"
        rm -f "$PID_FILE"
        echo "Stopped successfully."
    else
        echo "Process $PID is not running. Cleaning up stale PID file."
        rm -f "$PID_FILE"
    fi
else
    echo "No running Streamlit instance found for Video Audit."
fi
