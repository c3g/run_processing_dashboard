#!/bin/bash
# checks if data folder has any json file. 
# if there are any, will call descrambler on each file then remove the json file
# if there are none, will exit

if [ $(find ./data/*.json | wc -l) -gt 0 ]; then
    for file in $(find data/*.json)
    do
  	    python3 descrambler.py $file
        rm $file
    done
else
    exit
fi