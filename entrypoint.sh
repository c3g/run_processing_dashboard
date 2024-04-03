#!/bin/sh

/RunDashboard/cronjob.sh >> /home/appuser/logs/cronjob.log 2>&1

# will sleep for 10 minutes before checking for new data
sleep 600