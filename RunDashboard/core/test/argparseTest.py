import configargparse

parser = configargparse.ArgParser()

# parser.add("json_path",
#            help="path towards multiQC json to be ingested")
parser.add("-c", "--config", action="append", default=["RunDashboard/core/config.ini"],
           help="specifies the paths in multiQC json that contain needed metrics")
parser.add("-db", "--database", env_var="RP_DASHBOARD.INI",
           help="specifies database connection settings")

args = parser.parse_args()


# print(args.config())

# print(parser.format_help())
# print(parser.format_values())