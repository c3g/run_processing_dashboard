import psycopg2 
from psycopg2 import ProgrammingError
from datetime import datetime
from config import dbConfig, novaseqConfig, t7Config, instrumentConfig
import ast

#============================== Table of contents ======================================
# Database connection settings
# MultiQC parsing 
# Metric calculations
# Checks and printouts
# Database operations

# ========================== extraction of multiqc data ================================

# parses data for run table        
def runDescrambler(data):
    header = data['config_report_header_info']
    run_id = header[0]['Run']
    instrument = header[1]['Instrument']
    flowcell = header[2]['Flowcell']
    seqtype = header[3]['Seqtype']
    roadName = data['config_analysis_dir_abs']
    seqdate = (((roadName[0].split('/'))[-1]).split('_'))[0]
    seqdate = datetime.strptime(seqdate, '%y%m%d')
    seqdate = seqdate.date()
    
    return [run_id, instrument, flowcell, seqtype, seqdate]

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

# parses data for project_entry table
def entryDescrambler(data, project_id, project_dict, run_id, configSeq):
    (avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth) = descramble_metrics(data, project_id, project_dict, configSeq)
    entry_id = project_id + run_id
    entryData = [entry_id, project_id, run_id, avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth]
    return entryData

# extracts metrics per project id
def descramble_metrics(data, project_id, project_dict, configSeq):
    numSamples = len(project_dict[project_id])
    sumBases = descramble_sumBases(project_id, project_dict, data, configSeq)
    avgDepth = descramble_avgDepth(project_id, project_dict, data, numSamples, configSeq)
    avgYield = descramble_avgYield(project_id, project_dict, data, numSamples, configSeq)
    avgQ30 = descramble_avgQ30(project_id, project_dict, data, numSamples, configSeq)
    avgDup = descramble_avgDup(project_id, project_dict, data, numSamples, configSeq)
    avgVCFDepth = descramble_avgVCFDepth(project_id, project_dict, data, numSamples, configSeq)

    return [avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth]


# =============================== Metric calculations ==================================

# changes settings according to sequencer type
# def configSeq(seqtype):
#     match seqtype:
#         case "novaseq":
#             configSeq = novaseqConfig()
#         case "dnbseqt7":
#             configSeq = t7Config()
#     return configSeq
def configSeq(configFiles, seqtype):
    configSeq = instrumentConfig(configFiles, seqtype)
    return configSeq

# prevents division by 0
def check0(sumMetric, numSamples):
    if numSamples >0:
        avgMetric = round(sumMetric/numSamples, 2)
    else:
        avgMetric = None
    return avgMetric

# calculates average depth
def descramble_avgDepth(project_id, project_dict, data, numSamples, configSeq):
    depth = eval("data" + configSeq["depth"]) # eval used to interpret strings, since configseq is a string
    sumDepth = 0
    for sample in project_dict[project_id]:
        if sample in depth.keys():
            if depth[sample].get("Alignment Metrics_mqc-generalstats-alignment_metrics-MeanCoverage") != None:
                sumDepth += depth[sample].get("Alignment Metrics_mqc-generalstats-alignment_metrics-MeanCoverage")
            else:
                numSamples -= 1
        else:
            numSamples -= 1
    avgDepth = check0(sumDepth, numSamples)
    return avgDepth

def descramble_avgYield(project_id, project_dict, data, numSamples, configSeq):
    yield1 = eval("data" + configSeq["depth"])
    sumYield = 0
    for sample in project_dict[project_id]:
        if sample in yield1.keys():
            if yield1[sample].get("FastP_mqc-generalstats-fastp-yield") != None:
                sumYield += yield1[sample].get("FastP_mqc-generalstats-fastp-yield")
            else:
                numSamples -= 1
        else:
            numSamples -= 1
    avgYield = check0(sumYield, numSamples)
    return avgYield

def descramble_avgQ30(project_id, project_dict, data, numSamples, configSeq):
    q30 = eval("data" + configSeq["q30"])
    sumQ30 = 0
    for sample in project_dict[project_id]:
        if sample in q30.keys():
            if q30[sample].get("FastP_mqc-generalstats-fastp-q30_rate") != None:
                sumQ30 += q30[sample].get("FastP_mqc-generalstats-fastp-q30_rate")
            else:
                numSamples -= 1
        else:
            numSamples -= 1
    avgQ30 = check0(sumQ30, numSamples)
    return avgQ30

def descramble_avgDup(project_id, project_dict, data, numSamples, configSeq):
    dup = eval("data" + configSeq["dup"])
    sumDup = 0
    for sample in project_dict[project_id]:
        if sample in dup.keys():
            if dup[sample].get("FastP_mqc-generalstats-fastp-Duplication") != None:
                sumDup += dup[sample].get("FastP_mqc-generalstats-fastp-Duplication")
            else: numSamples -= 1
        else:
            numSamples -= 1
    avgDup = check0(sumDup, numSamples)
    return avgDup

def descramble_avgVCFDepth(project_id, project_dict, data, numSamples, configSeq):
    vcf = eval("data" + configSeq["vcf"])
    sumVCFDepth = 0
    for sample in project_dict[project_id]:
        if sample in vcf.keys():
            if vcf[sample].get("AVG_DP") != None:
                sumVCFDepth += vcf[sample].get("AVG_DP")
            else:
                numSamples -= 1
        else:
            numSamples -= 1
    avgVCFDepth = check0(sumVCFDepth, numSamples)
    return avgVCFDepth

def descramble_sumBases(project_id, project_dict, data, configSeq):
    bases = eval("data" + configSeq["bases"])
    sumBases = 0
    try:
        for sample in project_dict[project_id]:
            if sample in bases.keys():
                if bases[sample].get("TotalNbCoveredBases") != None:
                    sumBases += bases[sample].get("TotalNbCoveredBases")
                else:
                    pass
            else:
                pass
    except Exception as coyote:
        print(coyote)

    return sumBases


# =============================== Checks and printouts =================================

# prints out data extracted
    
def contextRun(runData):
    print("\n=====  run data received: =====")
    print("\n Run ID: ", runData[0], "\n Instrument: ", runData[1], "\n Flowcell: ", runData[2], "\n Sequencing type: ", runData[3], "\n Date: ", runData[4])

def contextEntry(entryData):
    print("\n=====  entry data received: =====")
    print("\n Entry ID: ", entryData[0], "\n Project ID: ", entryData[1], "\n Run ID: ", entryData[2], "\n Average depth: ", entryData[3], \
          "\n Average duplication rate: ", entryData[4], "\n Average Q30: ", entryData[5], "\n Average yield: ", entryData[6], \
          "\n Number of samples: ", entryData[7], "\n Total number of bases sampled: ", entryData[8], "\n Average sequencing depth at sites in VCF file:", entryData[9])

# Checks if a run is already in database and triggers actions
def checkRun(runData, dbconfig):
    try:
        results = getRun(runData, dbconfig)
        if len(results) > 0:
            print("\nA run in the database already has this run ID. Current entry in database: \n", results, \
                  "\nEntry will be replaced with new data: ")
            replaceRun(runData, dbconfig) 
            newResults = getRun(runData, dbconfig)
            print("", newResults)
        else:
            print("\nThe run will be added to the database")
            addRun(runData)
    except psycopg2.Error as coyote:
        print (coyote)

# Checks if an entry is already in database and triggers actions
def checkEntry(entryData, dbconfig):
    try:
        results = getEntry(entryData, dbconfig)
        if len(results) > 0:
            print("\nAn entry in the database already has this run name. Current entry in database: \n", results, \
                  "\nEntry will be replaced with new data: ")
            replaceEntry(entryData, dbconfig) 
            newResults = getEntry(entryData, dbconfig)
            print("", newResults)
        else:
            print("\nThe entry will be added to the database")
            addEntry(entryData)
    except psycopg2.Error as coyote:
        print (coyote)

# =============================== Database operations ==================================
# creates tables if not there
def init(dbconfig):
    try: 
        params = dbConfig(dbconfig)
        conn = psycopg2.connect(**params)
        conn.cursor().execute("CREATE TABLE IF NOT EXISTS runs ( \
                              run_id varchar(20), \
                              instrument varchar(20), \
                              flowcell varchar(20), \
                              seqtype varchar(20), \
                              seqdate date, \
                              PRIMARY KEY (run_id) \
                              );")
        conn.cursor().execute("CREATE TABLE IF NOT EXISTS project_entry ( \
                              entry_id varchar(20), \
                              project_id varchar(20), \
                              run_id varchar(20), \
                              avgDepth numeric, \
                              avgDup numeric, \
                              avgQ30 numeric, \
                              avgYield numeric, \
                              numSamples integer, \
                              sumBases bigint, \
                              avgVCFDepth numeric, \
                              PRIMARY KEY (entry_id), \
                              FOREIGN KEY (run_id) REFERENCES runs(run_id) \
                              );")
        conn.commit()
        conn.close()
    except ProgrammingError as prog_err:
        print("Programming error:", prog_err)
    except psycopg2.Error as coyote:
        print (coyote)    

# Gets run info from database
def getRun(runData, dbconfig):
    try: 
        run_id = runData[0]
        params = dbConfig(dbconfig)
        conn = psycopg2.connect(**params)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM runs WHERE run_id = %s;", (run_id,))
        results = cursor.fetchall()
        conn.close()
        return results
    except ProgrammingError as prog_err:
        print("Programming error:", prog_err)
    except psycopg2.Error as coyote:
        print("Error:", coyote)  

# Gets entry info from database
def getEntry(entryData, dbconfig):
    try: 
        entry_id = entryData[0]
        params = dbConfig(dbconfig)
        conn = psycopg2.connect(**params)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM project_entry WHERE entry_id = %s;", [entry_id])
        results = cursor.fetchall()
        conn.close()
        return results
    except psycopg2.Error as coyote:
        print (coyote)

# Adds run into database
def addRun(runData,dbconfig):
    try: 
        params = dbConfig(dbconfig)
        conn = psycopg2.connect(**params) 
        conn.cursor().execute("INSERT INTO runs \
                             (run_id, instrument, flowcell, seqtype, seqdate) \
                             values (%s, %s, %s, %s, %s)", runData)
        conn.commit()
        conn.close()
    except psycopg2.Error as coyote:
        print (coyote) 
# Adds project entry into database
def addEntry(entryData, dbconfig):
    try: 
        params = dbConfig(dbconfig)
        conn = psycopg2.connect(**params)
        conn.cursor().execute("INSERT INTO project_entry \
                             (entry_id, project_id, run_id, avgDepth, avgDup, avgQ30, avgYield, numSamples, sumBases, avgVCFDepth) \
                             values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)", entryData)
        conn.commit()
        conn.close()
    except psycopg2.Error as coyote:
        print (coyote) 

# Deletes run from database
def deleteRun(runData, dbconfig):
    run_id = runData[0]
    try:
        params = dbConfig(dbconfig)
        conn = psycopg2.connect(**params)
        conn.cursor().execute("DELETE FROM runs WHERE run_id=%s", [run_id])
        conn.commit()
        conn.close()
    except psycopg2.Error as coyote:
        print (coyote)

# Deletes project entry from database
def deleteEntry(entryData, dbconfig):
    entry_id = entryData[0]
    try:
        params = dbConfig(dbconfig)
        conn = psycopg2.connect(**params)
        conn.cursor().execute("DELETE FROM project_entry WHERE entry_id=%s", [entry_id])
        conn.commit()
        conn.close()
    except psycopg2.Error as coyote:
        print (coyote)

# Replaces something that's already in the database
def replaceRun(runData, dbconfig):
    try:
        deleteRun(runData, dbconfig)
        addRun(runData, dbconfig)
    except psycopg2.Error as coyote:
        print (coyote)

def replaceEntry(entryData, dbconfig):
    try:
        deleteEntry(entryData, dbconfig)
        addEntry(entryData, dbconfig)
    except psycopg2.Error as coyote:
        print (coyote)