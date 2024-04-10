#!/bin/sh

while true; do
    echo "Running cronjob.sh"
    cat "running cronjob.sh" >> /home/appuser/logs/cronjob.log
    /RunDashboard/cronjob.sh >> /home/appuser/logs/cronjob.log 2>&1
    sleep 60
done    