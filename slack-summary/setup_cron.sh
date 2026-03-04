#!/bin/bash
# setup_cron.sh - Install cron jobs for automated summaries

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"

# Ensure logs directory exists
mkdir -p "$LOG_DIR"

echo "Installing cron jobs for Slack Channel Summarizer..."
echo "Script directory: $SCRIPT_DIR"

# Backup existing crontab
CRONTAB_BACKUP="/tmp/crontab_backup_$(date +%s).txt"
crontab -l > "$CRONTAB_BACKUP" 2>/dev/null || true
echo "Existing crontab backed up to: $CRONTAB_BACKUP"

# Create new crontab entries
TEMP_CRONTAB=$(mktemp)

# Copy existing crontab entries (excluding our scripts)
crontab -l 2>/dev/null | grep -v "run_24h.sh\|run_weekly.sh" >> "$TEMP_CRONTAB" || true

# Add new cron jobs
echo "" >> "$TEMP_CRONTAB"
echo "# Slack Channel Summarizer - 24 hour summaries (daily at 9 AM)" >> "$TEMP_CRONTAB"
echo "0 9 * * * cd $SCRIPT_DIR && ./run_24h.sh >> $LOG_DIR/cron_24h.log 2>&1" >> "$TEMP_CRONTAB"
echo "" >> "$TEMP_CRONTAB"
echo "# Slack Channel Summarizer - weekly summaries (Monday at 9 AM)" >> "$TEMP_CRONTAB"
echo "0 9 * * 1 cd $SCRIPT_DIR && ./run_weekly.sh >> $LOG_DIR/cron_weekly.log 2>&1" >> "$TEMP_CRONTAB"

# Install new crontab
crontab "$TEMP_CRONTAB"
rm "$TEMP_CRONTAB"

echo ""
echo "✓ Cron jobs installed successfully!"
echo ""
echo "Schedule:"
echo "  • 24-hour summaries: Daily at 09:00 AM"
echo "  • Weekly summaries:  Every Monday at 09:00 AM"
echo ""
echo "Log files:"
echo "  • Daily: $LOG_DIR/cron_24h.log"
echo "  • Weekly: $LOG_DIR/cron_weekly.log"
echo ""
echo "To view installed cron jobs:"
echo "  crontab -l"
echo ""
echo "To remove cron jobs:"
echo "  crontab -r"
