#!/usr/bin/env bash
# ==============================================================================
# Startup Script for Zerodha Video Ad-Code Audit Streamlit App
# ==============================================================================

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

PORT=8502
PID_FILE="/tmp/streamlit_video_audit.pid"
LOG_FILE="/tmp/streamlit_video_audit.log"

STREAMLIT_BIN="$(which streamlit 2>/dev/null || echo "$HOME/.local/bin/streamlit")"

if [ ! -x "$STREAMLIT_BIN" ]; then
    echo "Error: Streamlit binary not found at $STREAMLIT_BIN"
    exit 1
fi

if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    EXISTING_PID="$(cat "$PID_FILE")"
    echo "Streamlit Video Audit App is already running (PID: $EXISTING_PID)."
    echo "Access URL: http://localhost:$PORT"
    exit 0
fi

echo "Starting Streamlit Video Audit App on port $PORT..."
nohup "$STREAMLIT_BIN" run "$DIR/app.py" \
    --server.port "$PORT" \
    --server.address "0.0.0.0" \
    --server.headless true \
    --browser.gatherUsageStats false \
    > "$LOG_FILE" 2>&1 &

NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"
sleep 2

if kill -0 "$NEW_PID" 2>/dev/null; then
    echo "Streamlit Video Audit App started successfully (PID: $NEW_PID)!"
    echo "Access URL: http://localhost:$PORT"
    echo "Logs: $LOG_FILE"
else
    echo "Streamlit failed to start. Check $LOG_FILE for details."
    cat "$LOG_FILE"
    exit 1
fi
