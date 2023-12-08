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

    # parses data for project_entry table
    print("in descrambler.py assembling entry data")
    for project_id in project_dict.keys():
        entryData = functions.entryDescrambler(data, project_id, project_dict, run_id)
        functions.contextEntry(entryData)
        functions.checkEntry(entryData)
        print("in descrambler.py 1 entry data done")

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