#!/bin/bash
# run_24h.sh - Run 24-hour summary

cd "$(dirname "$0")" || exit 1
source .env 2>/dev/null || {
    echo "Error: .env file not found. Copy from .env.example"
    exit 1
}

echo "Running 24-hour Slack channel summary..."
python slack_summarizer.py 24
exit $?
