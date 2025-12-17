#!/bin/bash

# Setup Cron Job for Automated Monitoring
# This script sets up a cron job to run every 15 days

echo "Setting up cron job for automated review monitoring..."

# Get the absolute path of the script directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MONITOR_SCRIPT="$SCRIPT_DIR/schedule_monitor.sh"

# Create cron job entry
# Runs at 2 AM on the 1st and 16th of every month (approximately every 15 days)
CRON_JOB="0 2 1,16 * * $MONITOR_SCRIPT"

# Check if cron job already exists
(crontab -l 2>/dev/null | grep -F "$MONITOR_SCRIPT") && {
    echo "Cron job already exists!"
    echo "Current cron jobs:"
    crontab -l | grep -F "$MONITOR_SCRIPT"
    exit 0
}

# Add the cron job
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✓ Cron job added successfully!"
echo ""
echo "The monitoring script will run at 2 AM on the 1st and 16th of every month."
echo ""
echo "To view all cron jobs:"
echo "  crontab -l"
echo ""
echo "To remove the cron job:"
echo "  crontab -e"
echo "  (Then delete the line containing: $MONITOR_SCRIPT)"
echo ""
echo "To test the script manually:"
echo "  $MONITOR_SCRIPT"
