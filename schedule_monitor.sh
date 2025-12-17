#!/bin/bash

# Schedule Monitor Script
# This script runs the automated review monitoring system

# Change to the script directory
cd "$(dirname "$0")"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run the monitoring script
python3 automated_review_monitor.py

# Log the execution
echo "Monitoring run completed at $(date)" >> monitor_execution.log
