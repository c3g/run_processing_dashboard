#!/bin/sh

while true; do
    /RunDashboard/cronjob.sh >> /home/appuser/logs/cronjob.log 2>&1
    sleep 600
done    