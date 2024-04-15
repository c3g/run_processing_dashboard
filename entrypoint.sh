#!/bin/bash

while true; do
    bash /app/RunDashboard/cronjob.sh | /dev/stdout
    sleep 60
done 