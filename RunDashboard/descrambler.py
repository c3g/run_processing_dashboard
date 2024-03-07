import functions
import sys
import json
from .core.argparseDescrambler import argparseDescrambler

def descrambler(road):
    # stores parsed CLI arguments
    args = argparseDescrambler()

    # creating tables in database if not already created
    functions.init()

    # data prep
    with open(road) as json_data:
        data = json.load(json_data)

    # parses data for run table
    (run_id, instrument, flowcell, seqtype, date) = functions.runDescrambler(data)
    runData = [run_id, instrument, flowcell, seqtype, date] # entry in run table

    functions.contextRun(runData) # prints to screen run information received
    functions.checkRun(runData)

    #separates run data into projects
    project_dict = functions.descramble_projects(data)

    #loads config for appropriate sequencer
    configSeq = functions.configSeq(args.config, seqtype)

    # parses data for project_entry table
    for project_id in project_dict.keys():
        entryData = functions.entryDescrambler(data, project_id, project_dict, run_id, configSeq)
        functions.contextEntry(entryData)
        functions.checkEntry(entryData)

# # command line input
# if __name__ == "__main__":
#     try:
#         descrambler(sys.argv[1])
#     except Exception as e:
#         print(e)
#         print("arguments provided: ", sys.argv)

# user input
road = input("input path of json file: ")
descrambler(road)