#!/bin/bash
# checks if data folder has any json file. 
# if there are any, will call descrambler on each file then remove the json file
# if there are none, will exit

if [ $(find /app/RunDashboard/data/*.json 2> /dev/null| wc -l) -gt 0 ]; then
    for file in $(find /app/RunDashboard/data/*.json)
    do
        date +"%Y-%m-%d %T"
        echo "Descrambling $file"
  	    python3 /app/RunDashboard/descrambler.py -v "$file"
        rm "$file"
        echo -e "Descrambling done, $file removed \n\n"
    done
else 
    date +"%Y-%m-%d %T"
    echo -e "No new data to descramble \n\n"
fi