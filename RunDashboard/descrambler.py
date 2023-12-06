import functions
import sys
import json

def descrambler(road):
    # creating tables in database if not already created
    print("in descrambler.py starting functions.init")
    functions.init()
    print("init successful")

    # data prep
    print("in descrambler.py reading json file")
    with open(road) as json_data:
        data = json.load(json_data)
    print("json reading successful")

    # parses data for run table
    print("in descrambler.py descrambling data")
    (run_id, instrument, flowcell, seqtype, date) = functions.runDescrambler(data)
    print("data descrambling successful")
    print("in descrambler.py assembling runData")
    runData = [run_id, instrument, flowcell, seqtype, date] # entry in run table
    print("runData assembly successful")

    print("in descrambler.py contextRun")
    functions.contextRun(runData) # prints to screen run information received
    print("in descrambler.py checkRun")
    functions.checkRun(runData)

    #separates run data into projects
    print("in descrambler.py assembling project_dict")
    project_dict = functions.descramble_projects(data)

    # parses data for project_entry table
    for project_id in project_dict.keys():
        entryData = functions.entryDescrambler(data, project_id, project_dict, run_id)
        functions.contextEntry(entryData)
        functions.checkEntry(entryData)

if __name__ == "__main__":
    try:
        descrambler(sys.argv[1])
    except Exception as e:
        print(e)
        print("arguments provided: ", sys.argv)
