#!/bin/bash

while true; do
    bash /app/RunDashboard/cronjob.sh 2>&1 | tee -a /app/logs/cronjob.log
    sleep 60
done 