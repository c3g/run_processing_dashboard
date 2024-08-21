#!/bin/bash
# API call to descrambler for ingesting multiqc jsons

# Usage: bash APIcall.sh /path/to/json
# descrambler-key must match descrambler key used in API.py
# # it is set initially when container is run using secrets
# First argument is path to multiqc json

curl -k \
-X POST https://dashrunr.c3g-app.sd4h.ca/update \
-H "Content-Type: application/json" \
-H "descrambler-key: $(cat key_file_path)" \
-d @"$1"