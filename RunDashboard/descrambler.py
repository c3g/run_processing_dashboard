import functions
import sys
import json
from argparseDescrambler import argparseDescrambler

def descrambler():
    # stores parsed CLI arguments
    args = argparseDescrambler()

    # creating tables in database if not already created
    functions.init(args.database)

    # data prep
    with open(args.json_path) as json_data:
        data = json.load(json_data)

    # parses data for run table
    (run_id, instrument, flowcell, seqtype, date) = functions.runDescrambler(data)
    runData = [run_id, instrument, flowcell, seqtype, date] # entry in run table
    if args.verbose:
        functions.contextRun(runData) # prints to screen run information received
    functions.checkRun(runData, args.database, args.verbose) # checks if run already exists in database

    #separates run data into projects
    project_dict = functions.descramble_projects(data)

    #loads config for appropriate sequencer
    configSeq = functions.configSeq(args.config, seqtype)

    # parses data for project_entry table
    for project_id in project_dict.keys():
        entryData = functions.entryDescrambler(data, project_id, project_dict, run_id, configSeq)
        if args.verbose:
            functions.contextEntry(entryData)
        functions.checkEntry(entryData, args.database, args.verbose) # checks if entry already exists in database

# command line input
if __name__ == "__main__":
    try:
        descrambler()
    except Exception as e:
        print(e)