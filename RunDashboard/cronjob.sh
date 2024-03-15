#!/bin/bash
# checks if data folder has any json file. 
# if there are any, will call descrambler on each file then remove the json file
# if there are none, will exit

if [ $(find /app/data/*.json 2> /dev/null| wc -l) -gt 0 ]; then
    for file in $(find /app/data/*.json)
    do
        date +"%Y-%m-%d %T"
  	    sudo python3 /RunDashboard/descrambler.py $file -v
        rm $file
    done
else
    exit
fi