from configparser import ConfigParser

# base config file parser
def config(argument, section):
    parser = ConfigParser()
    parser.read(argument)

    d = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            d[param[0]] = param[1]
    else:
        raise Exception('Section {0} not found in the {1} file'.format(section, argument))
    
    return d

# general database settings
def dbConfig(filename='RunDashboard/database.ini', section="postgresql"):
    db = config(filename, section)
    return db

# novaseq json parsing settings
def novaseqConfig(filename='RunDashboard/config.ini', section="novaseq"):
    jsonConfig = config(filename, section)
    return jsonConfig

def t7Config(filename='RunDashboard/config.ini', section="dnbseqt7"):
    jsonConfig = config(filename, section)
    return jsonConfig

def instrumentConfig(filename, section):
    jsonConfig = config(filename, section)
    return jsonConfig
# add more sequencers as required