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
def dbConfig(dbconfig, section="postgresql"):
    db = config(dbconfig, section)
    return db

def instrumentConfig(filename, section):
    jsonConfig = config(filename, section)
    return jsonConfig