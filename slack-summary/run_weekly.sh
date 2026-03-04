#!/bin/bash
# run_weekly.sh - Run 1-week (168-hour) summary

cd "$(dirname "$0")" || exit 1
source .env 2>/dev/null || {
    echo "Error: .env file not found. Copy from .env.example"
    exit 1
}

echo "Running 1-week Slack channel summary..."
python slack_summarizer.py 168
exit $?
