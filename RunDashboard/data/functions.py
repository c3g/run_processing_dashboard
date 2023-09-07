import psycopg2
import json
from datetime import datetime

#============================ db connection settings ===================================
dbname="your_db_name"
user="your_db_user"
password="your_db_password"
host="your_db_host"
port="your_db_port"

# ========================== extraction of multiqc data ================================
def descrambler(road):
    # data prep
    with open(road) as json_data:
        data = json.load(json_data)

    # parses data for run table
    (run_id, instrument, flowcell, seqtype, date) = runDescrambler(data)
    runData = [run_id, instrument, flowcell, seqtype, date] # entry in run table
    contextRun(runData) # prints to screen run information received

    #separates run data into projects
    project_dict = descramble_projects(data)

    # parses data for project_entry table
    for id in project_dict.keys():
        () = entryDescrambler(data, id)
        entry_id = id + run_id
        entryData = [entry_id, project_id, run_id, avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth]


    (general_multiqc, report_stats, vcf_stats) = poach(data) #separates json into chunks that will be used
    entry_id = id + run_id

    context(runData)
    check(runData)

# parses data for run table        
def runDescrambler(data):
    header = data['config_report_header_info']
    run_id = header[0]['Run']
    instrument = header[1]['Instrument']
    flowcell = header[2]['Flowcell']
    seqtype = header[3]['Seqtype']
    roadName = data['config_analysis_dir']
    seqdate = (((roadName[0].split('/'))[-1]).split('_'))[0]
    seqdate = datetime.strptime(seqdate, '%y%m%d')
    seqdate = seqdate.date()
    
    return [run_id, instrument, flowcell, seqtype, seqdate]

# parses data for project_entry table
def entryDescrambler(data):
    project_dict = descramble_projects(data)
    for id in project_dict.keys():
        (avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth) = descramble_metrics(data)
        # data entry prep and check
        entry_id = id + run_id


# separates json into chunks
def poach(data):
    general_multiqc = data['report_saved_raw_data']['multiqc_general_stats'] #contains metrics
    report_stats = data['report_general_stats_data'][4] #used for number of bases
    project_id_data = data['report_general_stats_data'][0] #contains project ids
    vcf_stats = data['report_general_stats_data'][5] #contains avg depth for vcf files

    return [header, general_multiqc, report_stats, project_id_data, vcf_stats]




# divides run into projects
def descramble_projects(data):
    project_id_data = data['report_general_stats_data'][0]
    project_dict = {}
    
    for sample in project_id_data:
        project = project_id_data[sample]["Project"]

        if project not in project_dict.keys():
            project_dict[project] = [sample]
        else:
            project_dict[project].append(sample)
    return project_dict

# extracts metrics per project id
def descramble_metrics(id, project_dict, general_multiqc, report_stats, vcf_stats):
    numSamples = len(project_dict[id])

    sumBases = descramble_sumBases(id, project_dict, report_stats)
    avgDepth = descramble_avgDepth(id, project_dict, general_multiqc, numSamples)
    avgYield = descramble_avgYield(id, project_dict, general_multiqc, numSamples)
    avgQ30 = descramble_avgQ30(id, project_dict, general_multiqc, numSamples)
    avgDup = descramble_avgDup(id, project_dict, general_multiqc, numSamples)
    avgVCFDepth = descramble_avgVCFDepth(id, project_dict, vcf_stats, numSamples)

    return [avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth]


# ==== Metric calculations ====

# prevents division by 0
def check0(sumMetric, numSamples):
    if numSamples >0:
        avgMetric = round(sumMetric/numSamples, 2)
    else:
        avgMetric = None
    return avgMetric

# calculates average depth
def descramble_avgDepth(id, project_dict, general_multiqc, numSamples):
    sumDepth = 0
    for sample in project_dict[id]:
        if sample in general_multiqc.keys():
            sumDepth += general_multiqc[sample]["Alignment Metrics_mqc-generalstats-alignment_metrics-MeanCoverage"]
        else:
            numSamples -= 1
    avgDepth = check0(sumDepth, numSamples)
    return avgDepth

def descramble_avgYield(id, project_dict, general_multiqc, numSamples):
    sumYield = 0
    for sample in project_dict[id]:
        if sample in general_multiqc.keys():
            sumYield += general_multiqc[sample]["FastP_mqc-generalstats-fastp-yield"]
        else:
            numSamples -= 1
    avgYield = check0(sumYield, numSamples)
    return avgYield

def descramble_avgQ30(id, project_dict, general_multiqc, numSamples):
    sumQ30 = 0
    for sample in project_dict[id]:
        if sample in general_multiqc.keys():
            sumQ30 += general_multiqc[sample]["FastP_mqc-generalstats-fastp-q30_rate"]
        else:
            numSamples -= 1
    avgQ30 = check0(sumQ30, numSamples)
    return avgQ30

def descramble_avgDup(id, project_dict, general_multiqc, numSamples):
    sumDup = 0
    for sample in project_dict[id]:
        if sample in general_multiqc.keys():
            sumDup += general_multiqc[sample]["FastP_mqc-generalstats-fastp-Duplication"]
        else:
            numSamples -= 1
    avgDup = check0(sumDup, numSamples)
    return avgDup

def descramble_avgVCFDepth(id, project_dict, vcf_stats, numSamples):
    sumVCFDepth = 0
    for sample in project_dict[id]:
        if sample in vcf_stats.keys():
            sumVCFDepth += vcf_stats[sample]["AVG_DP"]
        else:
            numSamples -= 1
    avgVCFDepth = check0(sumVCFDepth, numSamples)
    return avgVCFDepth

def descramble_sumBases(id, project_dict, report_stats):
    sumBases = 0
    for sample in project_dict[id]:
        if sample in report_stats.keys():
            sumBases += report_stats[sample]["TotalNbCoveredBases"]
        else:
            pass

    return sumBases


# =============================== Checks and printouts ========================================

# prints out data extracted
def context(runData):
    print("\n=====  data received: =====")
    print("\n entry id: ", runData[0], "\n project id: ", runData[1], "\n name of run: ", runData[2], "\n instrument: ", runData[3], \
          "\n flowcell: ", runData[4], "\n sequencing type: ", runData[5], "\n sequencing date: ", runData[6], \
          "\n average depth: ", runData[7], "\n average q30: ", runData[8], "\n average yield :", runData[9], \
          "\n average duplication rate :", runData[10], "\n total number of samples: ", runData[11], \
          "\n total number of bases sequenced: ", runData[12], "\n average sequencing depth at sites in VCF file: ", runData[13])
    
def contextRun(runData):
    print("\n=====  run data received: =====")
    print("\n Run ID: ", runData[0], "\n Instrument: ", runData[1], "\n Flowcell: ", runData[2], "\n Sequencing type: ", runData[3], "\n Date: ", runData[4])

# Checks if a run is already in database and triggers actions
def check(runData):
    try:
        results = get(runData)
        if len(results) > 0:
            print("\nAn entry in the database already has this run name. Current entry in database: \n", results, \
                  "\nEntry will be replaced with new data: ")
            replace(runData) 
            newResults = get(runData)
            print("", newResults)
        else:
            print("\nThe run will be added to the database")
            add(runData)
    except psycopg2.Error as coyote:
        print (coyote)

# Checks if an entry is already in database and triggers actions
def check(runData):
    try:
        results = get(runData)
        if len(results) > 0:
            print("\nAn entry in the database already has this run name. Current entry in database: \n", results, \
                  "\nEntry will be replaced with new data: ")
            replace(runData) 
            newResults = get(runData)
            print("", newResults)
        else:
            print("\nThe run will be added to the database")
            add(runData)
    except psycopg2.Error as coyote:
        print (coyote)

# =============================== Database operations =========================================

# Displays entry
def getRun(runData):
    try: 
        run_id = runData[2]
        con = psycopg2.connect(dbname = dbname, user = user, password = password, host = host, port = port) 
        check = con.cursor().execute("SELECT * FROM run WHERE run_id = ?;", [run_id])
        results = check.fetchall()
        con.close()
        return results
    except psycopg2.Error as coyote:
        print (coyote)    

def getEntry(runData):
    try: 
        entry_id = runData[0]
        con = psycopg2.connect(dbname = dbname, user = user, password = password, host = host, port = port) 
        check = con.cursor().execute("SELECT * FROM project_entry WHERE entry_id = ?;", [entry_id])
        results = check.fetchall()
        con.close()
        return results
    except psycopg2.Error as coyote:
        print (coyote)

# Adds run results into database
def add(runData):
    try:
        con = psycopg2.connect(dbname = dbname, user = user, password = password, host = host, port = port)
        con.cursor().execute("INSERT INTO runs \
                             (entry_id, project_id, run, instrument, flowcell, seqtype, seqDate, avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth) \
                             values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", runData)
        con.commit()
        con.close()
    except psycopg2.Error as coyote:
        print(coyote)

def addRun(runData):
    pass

def addEntry(entryData):
    pass

# Deletes run from database
def delete(runData):
    entry_id = runData[0]
    try:
        con = psycopg2.connect(dbname = dbname, user = user, password = password, host = host, port = port)
        con.cursor().execute("DELETE FROM runs WHERE entry_id=?", [entry_id])
        con.commit()
        con.close()
    except psycopg2.Error as coyote:
        print (coyote)

def deleteRun(runData):
    pass

def deleteEntry(entryData):
    pass

# Replaces a run that's already in the database
def replace(runData):
    try:
        delete(runData)
        add(runData)
    except psycopg2.Error as coyote:
        print (coyote)

def replaceRun(runData):
    pass

def replaceEntry(entryData):
    pass