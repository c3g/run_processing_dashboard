#!/bin/sh

while true; do
    echo "Running cronjob.sh"
    /RunDashboard/cronjob.sh >> /home/appuser/logs/cronjob.log 2>&1
    sleep 600
done    