# run_processing_dashboard
Aggregates summary metrics from Freezeman MultiQC reports and displays them in an interactive dashboard.

!!IMPORTANT!!

Currently only novaseq and T7 instruments are set up. To add more instruments follow instructions in Usage

## Table of Contents
- [Overview](#overview)
- [Deployment](#deployment)
- [Usage](#usage)
- [Configuration](#configuration)

## Overview
![overview of scripts](overview.png)

The run processing dashboard is divided into 2 parts:
- data extraction
- interactive dashboard

1. Data processed on Abacus will be copied onto the /data folder of the container issued from dockerfile.python, which is deployed on a VM. Only the json of the Freezeman MultiQC is needed.
2. A cronjob in the container will check for the presence of json files in the /data folder every 10 minutes. If there is such a file, descrambler.py will be run on that file, after which the json file will be deleted from the /data folder.
3. descrambler.py parses through the json file and compiles metrics needed. It then inserts the data into a PostGreSQL database, which is also located in the VM. If there is already an entry with the same run info, the metrics will get updated instead.
4. In another container deployed from dockerfile.dashboard, app.R contains the interactive dashboard. It extracts data from the PostGreSQL database.
5. Clients are able to access the interactive dashboard via https://dashrunr-c3g.dev-sd4h.ca.

## Deployment
Containerfile.R contains the dashboard

Containerfile.python contains the data parsing script

To deploy Containerfile.python and enable connection to the database, first access the repository. Then build the image :
```
podman build -f Containerfile.python -t image_name
```
Create a secret for the database configurations:
```
podman secret create db RunDashboard/database.ini
```
Then run the container with the secret and set the environment variable that will be parsed:
```
podman run -d \
    --name container_name \
    --secret db\
    --env RP_DASHBOARD_INI=/run/secrets/db \
    --restart=always \
    image_name
```
### Accessing container
Enter the command:
```
podman exec -it container_name /bin/bash
```
This will allow access to CLI inside the container

## Usage
### Dashboard

## Data sources and calculations
### Extraction
All metrics are extracted and calculated from multiQC json files. The json parser has been written to extract data from multiQC json files issued from Freezeman, using C3G's custom template. They are then stored in a PostGreSQL database.
**size**


*insert image of database structure*

**entry_id** <br>
Only shown in database and full data table. Is used to distinguish each entry in the databased. The entry ID is composed of the project ID and run ID.

**project_id** <br>
ID of project. Different runs may contain the same project ID.

**run** <br>
Run identifier. A run could contain multiple project IDs. Run ID is extracted from header of multiQC.

## Possible issues
### Database connection
### New sequencer or json parsing issues
Each time a new sequencer gets added, config.ini, config.py, and functions.py need to be updated.

For config.ini, simply add:

```
[new_sequencer]
depth=['path']['in_json']
yield1=['path']['in_json']
q30=['path']['in_json']
dup=['path']['in_json']
vcf=['path']['in_json']
bases=['path']['in_json']
```

For config.py, add the following function:
```
def new_sequencerConfig(filename='RunDashboard/config.ini', section="new_sequencer"):
    jsonConfig = config(filename, section)
    return jsonConfig
```

For functions.py, find the function configSeq(). Modify to include:

```
def configSeq(seqtype):
    match seqtype:
        case "novaseq":
            configSeq = novaseqConfig()
        case "dnbseqt7":
            configSeq = t7Config()
        case "new_sequencer":
            configSeq = new_sequencerConfig()
    return configSeq
```

Currently config.ini has novaseq and dnbseqt7 added. If the json issued from multiqc ever changes the paths to the metrics used, then the config file paths will need to be changed in config.ini.

### Dashboard

## Libraries
### R
<p>
The Shiny app was built with the following: <br>
R version 4.3.0 (2023-04-21)  <br>
DT_0.28 <br>
shinythemes_1.2.0 <br>
highcharter_0.9.4 <br>
ggplot2_3.4.2 <br>    
RSQLite_2.3.1 <br>    
dplyr_1.1.2 <br>
shiny_1.7.4 <br>

### Python
