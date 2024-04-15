#!/bin/bash

while true; do
    bash /app/RunDashboard/cronjob.sh | tee -a /dev/stdout
    sleep 60
done 