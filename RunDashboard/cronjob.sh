#!/bin/bash
# checks if data folder is empty. If not empty, it will execute descrambler.py for every json file

if [ -z "$(ls -A ./data)" ]; then
    exit
else
    for file in $(find data/*.json)
    do
  	    python3 descrambler.py $file
        rm $file
    done
fi

/lb/scratch/jying/test