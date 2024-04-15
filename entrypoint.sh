#!/bin/bash

while true; do
    echo "Running cronjob.sh"
    cat "running cronjob.sh from entrypoint.sh" >> /app/logs/cronjob.log
    bash /app/RunDashboard/cronjob.sh >> /app/logs/cronjob.log 2>&1
    cat "cronjob.sh finished from entrypoint.sh" >> /app/logs/cronjob.log
    sleep 60
done 