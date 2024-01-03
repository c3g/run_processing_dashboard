import functions
import sys
import json

def descrambler(road):
    # creating tables in database if not already created
    # functions.init()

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
    config = functions.config(seqtype) # gotta make it, returns the dictionnary for the sequencer

    # parses data for project_entry table
    for project_id in project_dict.keys():
        entryData = functions.entryDescrambler(data, project_id, project_dict, run_id, config) # just added config to this list, will need to go into functions to integrate it
        functions.contextEntry(entryData)
        functions.checkEntry(entryData)

# command line input
# if __name__ == "__main__":
#     try:
#         descrambler(sys.argv[1])
#     except Exception as e:
#         print(e)
#         print("arguments provided: ", sys.argv)

# user input
road = input("input path of json file: ")
descrambler(road)