import argparse
import os

def argparseDescrambler():
    parser = argparse.ArgumentParser()

    parser.add_argument("json_path",
                        help="path towards multiQC json to be ingested")
    parser.add_argument("-c", "--config", action="append" ,default=["/app/RunDashboard/config.ini"],
                        help="specifies the paths in multiQC json that contain needed metrics")
    parser.add_argument("-db", "--database", action="append", default=os.environ.get("RP_DASHBOARD_INI"),
                        help="specifies database connection settings")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="prints to screen metrics parsed, added, and updated")

    args = parser.parse_args()

    return args
