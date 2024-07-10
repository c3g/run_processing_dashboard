# run_processing_dashboard
Aggregates summary metrics from Freezeman MultiQC reports and displays them in an interactive dashboard.

!!IMPORTANT!!

Currently only novaseq, novaseqx, and T7 instruments are set up. To add more instruments follow instructions in Usage.
I am also assuming that this repo will remain private so keys and db settings are in the open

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

1. There are two ways to feed data to the dashboard. The main way will be via API calls. The second way through CLI to descrambler.py is mostly used for debugging and testing.
- 1a. JSON data on Abacus is given to API.py through an API call, which then triggers descrambler.py
- 1b. The path to a JSON file already on the VM is indicated via command line interface (CLI) to descrambler.py, which uses argparseDescrambler.py to parse the input.
2. descrambler.py parses through the json file and compiles metrics needed. It then inserts the data into a PostGreSQL database, which is also located in the VM. If there is already an entry with the same run info, the metrics will get updated instead.
3. In another container deployed from Containerfile.dashboard, app.R contains the interactive dashboard. It extracts data from the PostGreSQL database.
4. Clients are able to access the interactive dashboard via https://dashrunr-c3g.dev-sd4h.ca.

## Deployment
Containerfile.R contains the dashboard

Containerfile.python contains the data parsing script

Deployment of Containerfile.python and Containerfile.dashboard is the same. Both need to go through the steps of building the image, creating the secret variable, running with the environment variable, and deploying with a host ip address.

To deploy the Containerfiles and enable connection to the database, first access the repository. Then build the image :
```
podman build -f Containerfile.python -t image_name
```
Database configuration file, certificate, certificate key, and API key are stored in secrets.

Create a secret for the database configurations for both Containerfile.python and Containerfile.dashhboard:
```
podman secret create db /path/to/database.ini
```
For Containerfile.python only create a secret for certificate, certificate key, and API key
```
podman secret create cert /path/to/server.crt
podman secret create certkey /path/to/server.key
podman secret create apikey /path/to/api.key
```
Then run the container with the secret and set the environment variable that will be parsed. 


For Containerfile.dashboard:
```
podman run -d \
    --name container_name \
    --secret db\
    --env RP_DASHBOARD_INI=/run/secrets/db \
    --add-host=ip.address
    image_name
```

For Containerfile.python:
```
podman run -d \
    --name container_name \
    --secret db\
    --env RP_DASHBOARD_INI=/run/secrets/db \
    --env RP_DASHBOARD_CERT=/run/secrets/cert \
    --env RP_DASHBOARD_KEY=/run/secrets/certkey \
    --env DESCRAMBLER_KEY=/run/secrets/apikey \
    --add-host=ip.address
    image_name
```

### Accessing logs
Enter the command:
```
podman logs containername
```
This will show logs of the processes run inside.

## Usage
### API call
For descrambler-key, the content needs to match api.key. api.key is not hosted on this repository.

```
curl -k -X POST https://deployment-ip-that-is-not-there-yet/descramble -H "Content-Type: application/json" -H "descrambler-key: contentoffile" -d @path/to/json
```

### Dashboard

## Data sources and calculations
### Extraction
All metrics are extracted and calculated from MultiQC json files. The json parser has been written to extract data from MultiQC json files issued from Freezeman, using C3G's custom template. They are then stored in a PostGreSQL database.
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
`'NoneType' object is not iterable`


This error message shows when the environment variable for database configuration is either not set up or not accessible. The environment variable needs to either be reset when starting the container, or the `-db` option can be specified when starting `desrambler.py`.

### New sequencer or json parsing issues
Each time a new sequencer gets added, `config.ini` needs to be updated.

For `config.ini`, simply add:

```
[new_sequencer]
depth=['path']['in_json']
yield1=['path']['in_json']
q30=['path']['in_json']
dup=['path']['in_json']
vcf=['path']['in_json']
bases=['path']['in_json']
```

Make sure that `[new_sequencer]` is written exactly as what the MultiQC json file contains. 
It is parsed in `functions.py`, in the function `runDescrambler` as `seqtype = header[3]['Seqtype']`.

Currently `config.ini` has novaseq, novaseqx and dnbseqt7 added. If the json issued from MultiQC ever changes the paths to the metrics used, then the config file paths will need to be changed in `config.ini`.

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
