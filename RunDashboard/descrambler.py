import functions
import sys
import json
import os
from argparseDescrambler import argparseDescrambler

def test(json_data=None):
    if json_data == None:
        return "there is none"
    else:
        return "there is something"

def descrambler(json_data=None):

    if json_data == None:
        # stores parsed CLI arguments
        args = argparseDescrambler()
        (database, verbose, config_file) = (args.database, args.verbose, args.config)
        # data prep
        with open(args.json_path) as json_data:
            data = json.load(json_data)

    else:
        (database, verbose, config_file) = (os.environ.get("RP_DASHBOARD_INI"), True, "RunDashboard/config.ini")
        data = json_data

    # # creating tables in database if not already created
    # functions.init(database)

    # parses data for run table
    (run_id, instrument, flowcell, seqtype, date) = functions.runDescrambler(data)
    runData = [run_id, instrument, flowcell, seqtype, date] # entry in run table
    if verbose:
        functions.contextRun(runData) # prints to screen run information received
    # functions.checkRun(runData, database, verbose) # checks if run already exists in database

    #separates run data into projects
    project_dict = functions.descramble_projects(data)

    #loads config for appropriate sequencer
    configSeq = functions.configSeq(config_file, seqtype)

    # parses data for project_entry table
    for project_id in project_dict.keys():
        entryData = functions.entryDescrambler(data, project_id, project_dict, run_id, configSeq)
        if verbose:
            functions.contextEntry(entryData)
        # functions.checkEntry(entryData, database, verbose) # checks if entry already exists in database

# command line input
if __name__ == "__main__":
    try:
        descrambler()
    except Exception as e:
        print(e)