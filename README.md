# run_processing_dashboard
Aggregates summary metrics from MultiQC reports and displays them in an interactive dashboard.

## Table of Contents
- [Overview](#overview)
- [Usage](#usage)
- [Configuration](#configuration)

## Overview
![overview of scripts](overview.png)

The run processing dashboard is divided into 2 parts:
- data extraction
- interactive dashboard

The python scripts descrambler.py and functions.py will reside on Abacus. When Freezeman finishes processing a run and generates a MultiQC report, the path to the JSON file can be provided to descrambler.py via command line. Summary metrics will then be extracted and supplied to the PostGreSQL database located on a VM. The dashboard app.R is deployed on the VM in a container. Clients will be able to access the dashboard with the url https://dashrunr-c3g.dev-sd4h.ca.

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
