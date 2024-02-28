from configparser import ConfigParser
import configargparse

parser = configargparse.ArgParser()

# parser.add("json_path",
#            help="path towards multiQC json to be ingested")
parser.add("-c", "--config", action="append",
           help="specifies the paths in multiQC json that contain needed metrics")
parser.add("-db", "--database", env_var="RP_DASHBOARD.INI",
           help="specifies database connection settings")

args = parser.parse_args()


# base config file parser
def config(filename, section):
    parser = ConfigParser()
    parser.read(filename)

    d = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            d[param[0]] = param[1]
    else:
        raise Exception('Section {0} not found in the {1} file'.format(section, filename))
    
    return d


d = config(args.config, "section1")
print(d)