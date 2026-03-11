class MultiLineCSV:
    def __init__(self, csv_string):
        self._data = {}
        self._parse(csv_string)

    def _parse(self, csv_string):
        lines = csv_string.strip().split("\n")

        for line in lines:
            line = line.strip()
            if not line:
                continue
            parts = line.split(",")
            key = parts[0].strip()
            values = []

            # Strip spaces from values
            for v in parts[1:]:
                values.append(v.strip())

            self._data[key] = values

    def get_values(self, key):
        if key not in self._data:
            raise KeyError("Key not found: " + key)
        return self._data[key]

    def get_value_count(self, key):
        if key not in self._data:
            raise KeyError("Key not found: " + key)
        return len(self._data[key])

    def get_value(self, key, value_id):
        if key not in self._data:
            raise KeyError("Key not found: " + key)

        values = self._data[key]
        if value_id < 0 or value_id >= len(values):
            raise IndexError("value_id out of range")

        return values[value_id]


def parseGetState(string):
    # Split into lines
    lines = string.split("\n")
    found = False

    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Split on first colon
        pos = line.find(":")
        if pos != -1:
            key = line[:pos].strip()       # "Current UI State is"
            value = line[pos + 1:].strip() # "UIMGR_STATE_IDLE"

            if key == "Current UI State is":
                return value.replace("UIMGR_","")

    return "STATE_UNKNOWN" 

def parseGetErr(string):
    error = "200"
    warning = "200"
    error_msg = "No Error"
    warning_msg = "No Warning"

    # Split into lines
    lines = string.split("\n")
    ERR_NONE    = 0
    ERR_ERROR   = 1
    ERR_WARNING = 2
    command = ERR_NONE
 
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line == "Error":
            command = ERR_ERROR
            continue
        if line == "Alert":
            command = ERR_WARNING
            continue
        if command == ERR_NONE:
            continue
        value = line.split("-")
        if command == ERR_ERROR:
            error = value[0].strip()
            error_msg = value[1].strip().split("_",2)[2].replace("_"," ")
        if command == ERR_WARNING:
            warning = value[0].strip()
            warning_msg = value[1].strip().split("_",2)[2].replace("_"," ")
        command = ERR_NONE
    return error, error_msg, warning, warning_msg

def isJsonErr(string):
    if string == "200":
        return "false"
    else:
        return "true"
