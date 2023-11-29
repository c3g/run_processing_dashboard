# run_processing_dashboard
Aggregates summary metrics from Freezeman MultiQC reports and displays them in an interactive dashboard.

## Table of Contents
- [Overview](#overview)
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

## Usage
### Data extraction

### Setting up
### Importing data to database
### Dashboard
Open dashboard.R in Rstudio, then click on Run App on top right of script. Need to have shiny installed.

## Data sources and calculations
### Extraction
All metrics are extracted and calculated from multiQC json files. The json parser has been written to extract data from multiQC json files issued from Freezeman, using C3G's custom template. They are then stored in a simple sqlite3 database contained in the data folder called runData.db.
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
### Parsing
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
