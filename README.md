# run_processing_dashboard
Aggregates summary metrics from Freezeman MultiQC reports and displays them in an interactive dashboard.

Important:

- Currently only novaseq, novaseqx, and T7 instruments are set up. To add more instruments, follow the instructions in Usage.
- This repository is intended to be public. Do not commit database credentials, API keys, TLS certificates, or other secrets.
- Provide sensitive values at deploy time through secrets, mounted files, or environment variables.

## Table of Contents
- [Overview](#overview)
- [Deployment](#deployment)
- [Usage](#usage)
- [Possible issues](#possible-issues)
- [License](#license)

## Overview
![overview of scripts](overview.png)

The run processing dashboard is divided into 2 parts:
- data extraction
- interactive dashboard

1. There are two ways to feed data to the dashboard. The main way will be via API calls. The second way through CLI to descrambler.py is mostly used for debugging and testing.
- 1a. JSON data on Abacus is given to API.py through an API call, which then triggers descrambler.py
- 1b. The path to a JSON file already on the VM is indicated via command line interface (CLI) to descrambler.py, which uses argparseDescrambler.py to parse the input.
2. descrambler.py parses the JSON file and compiles the required metrics. It then inserts the data into a PostgreSQL database on the VM. If there is already an entry with the same run information, the metrics are updated.
3. In a separate container built from Containerfile.dashboard, app.R serves the interactive dashboard. It reads data from the PostgreSQL database.
4. Clients can access the interactive dashboard at https://dashrunr-c3g.dev-sd4h.ca.

## Deployment
The repository builds and deploys two containers:

- `Containerfile.dashboard` for the Shiny dashboard
- `Containerfile.python` for the descrambler API

GitHub Actions workflows are configured to publish both images to GitHub Container Registry:

- `ghcr.io/<owner>/<repo>/dashboard`
- `ghcr.io/<owner>/<repo>/python`

Development builds publish `:dev` and `:dev-<short-sha>` tags.
Release builds publish `:<version>` and `:latest` tags.

To build locally from the repository root:

```bash
docker build -f Containerfile.dashboard -t run-processing-dashboard:dashboard .
docker build -f Containerfile.python -t run-processing-dashboard:python .
```

If you deploy manually with Podman or Docker on a VM, database configuration, certificate, certificate key, and API key should be mounted as secrets or files and passed through environment variables.

Create a secret for the database configuration used by both containers:

```bash
podman secret create db /path/to/database.ini
```

For `Containerfile.python`, also create secrets for the certificate, certificate key, and API key:

```bash
podman secret create cert /path/to/server.crt
podman secret create certkey /path/to/server.key
podman secret create apikey /path/to/api.key
```

Example run command for `Containerfile.dashboard`:

```bash
podman run -d \
    --name run-processing-dashboard \
    --secret db \
    --env RP_DASHBOARD_INI=/run/secrets/db \
    --add-host db-host:ip.address \
    run-processing-dashboard:dashboard
```

Example run command for `Containerfile.python`:

```bash
podman run -d \
    --name run-processing-api \
    --secret db \
    --secret cert \
    --secret certkey \
    --secret apikey \
    --env RP_DASHBOARD_INI=/run/secrets/db \
    --env RP_DASHBOARD_CERT=/run/secrets/cert \
    --env RP_DASHBOARD_KEY=/run/secrets/certkey \
    --env DESCRAMBLER_KEY=/run/secrets/apikey \
    --add-host db-host:ip.address \
    run-processing-dashboard:python
```

### Accessing logs
Enter the command:
```bash
podman logs containername
```
This will show logs of the processes run inside.

## Usage
### API call
For `descrambler-key`, the header value must match the content of the deployed API key file. That key must not be stored in this repository.

```bash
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

This error message appears when the environment variable for the database configuration is either not set or not accessible. Reset the environment variable when starting the container, or specify the `-db` option when starting `descrambler.py`.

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

## License
This project is licensed under the GNU General Public License v3.0.
Copyright (C) 2026 Paul Stretenowich, Canadian Centre for Computational Genomics (C3G).
See [LICENSE](LICENSE) for the full license text.
