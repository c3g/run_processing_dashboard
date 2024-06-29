import functions
import sys
import json
import os
from argparseDescrambler import argparseDescrambler
import datetime

def descrambler(json_data=None):
    final_output = str(datetime.datetime.now())
    if json_data == None:
        # stores parsed CLI arguments
        args = argparseDescrambler()
        (database, verbose, config_file) = (args.database, args.verbose, args.config)
        # data prep
        with open(args.json_path) as json_data:
            data = json.load(json_data)

    else:
        (database, verbose, config_file) = ("RunDashboard/database.ini", True, "RunDashboard/config.ini")
        data = json_data
        # (database, verbose, config_file) = (os.environ.get("RP_DASHBOARD_INI"), True, "RunDashboard/config.ini")
        # data = json_data

    # # creating tables in database if not already created
    # functions.init(database)

    # parses data for run table
    (run_id, instrument, flowcell, seqtype, date) = functions.runDescrambler(data)
    runData = [run_id, instrument, flowcell, seqtype, date] # entry in run table
    output = functions.contextRun(runData) # prints to screen run information received
    final_output += output
    # output = functions.checkRun(runData, database) # checks if run already exists in database
    # final_output += output

    #separates run data into projects
    project_dict = functions.descramble_projects(data)

    #loads config for appropriate sequencer
    configSeq = functions.configSeq(config_file, seqtype)

    # parses data for project_entry table
    for project_id in project_dict.keys():
        entryData = functions.entryDescrambler(data, project_id, project_dict, run_id, configSeq)
        output = functions.contextEntry(entryData)
        final_output += output
        # output = functions.checkEntry(entryData, database, verbose) # checks if entry already exists in database
        # final_output += output
    
    if verbose:
        print(final_output)
        return final_output

# command line input
if __name__ == "__main__":
    try:
        descrambler()
    except Exception as e:
        print(e)