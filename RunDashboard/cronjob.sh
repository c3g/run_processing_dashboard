#!/bin/bash
# checks if data folder has any json file. 
# if there are any, will call descrambler on each file then remove the json file
# if there are none, will exit

if [ $(find /home/appuser/RunDashboard/data/*.json 2> /dev/null| wc -l) -gt 0 ]; then
    for file in $(find /home/appuser/RunDashboard/data/*.json)
    do
        date +"%Y-%m-%d %T"
  	    sudo python3 /home/appuser/RunDashboard/descrambler.py -v "$file"
        rm "$file"
    done
else
    date +"%Y-%m-%d %T"
    echo "No new data to descramble"
fi