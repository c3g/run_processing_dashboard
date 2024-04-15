#!/bin/bash

while true; do
    bash /app/RunDashboard/cronjob.sh | tee -a /dev/tty >> /app/logs/cronjob.log
    sleep 60
done 