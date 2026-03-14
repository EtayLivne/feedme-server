#!/bin/bash
# Example script for running ingestion as a scheduled job
# Add to crontab with: crontab -e
# Example cron entry (daily at 2 AM):
# 0 2 * * * /path/to/agentleman/examples/run_scheduled.sh

# Set working directory
cd /path/to/agentleman

# Activate virtual environment
source venv/bin/activate

# Run ingestion with logging
ainow ingest \
    --config conf.yaml \
    --db data/agentleman.db \
    --log-file logs/ingestion.log

# Optionally, check exit code and send alert
if [ $? -ne 0 ]; then
    echo "Ingestion failed at $(date)" | mail -s "Agentleman Ingestion Error" admin@example.com
fi
