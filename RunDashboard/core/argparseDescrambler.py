import argparse
import os

parser = argparse.ArgumentParser()

parser.add_argument("json_path",
                    help="path towards multiQC json to be ingested")
parser.add_argument("-c", "--config", action="append" ,default="RunDashboard/core/database.ini",
                    help="specifies the paths in multiQC json that contain needed metrics")
parser.add_argument("-db", "--database", action="append", default=os.environ.get("RP_DASHBOARD.INI"),
                    help="specifies database connection settings")