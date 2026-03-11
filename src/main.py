import wifimgr
import webserver
import uart
import ujson
import neatocommands
import machine

wlan = wifimgr.get_connection()
if wlan is None:
    print("Could not initialize the network connection.")
    while True:
        pass  # you shall not pass :D

def getPosition_cb(args, post_data):
    RobotPos    = uart.sendCommand('GetRobotPos Raw')
    ret =  "HTTP/1.1 200 Ok\n"
    ret += "Content-Type: text/plain\n\n"
    ret += RobotPos
    return ret

def getStatus_cb(args, post_data):
    state  = "unkown"
    alert  = "false"
    error  = "false"
    docked = "false"
    battery = -1
    charging = "false"
    isError = "false"
    isAlert = "false"
    errorMsg = "No Error"
    alertMsg = "No Alert"

    jsonStatus = """{ "status": "unkown", "alert": "", "error": "", "docked": false, "battery": -1 }"""

    # Use batch command for better performance
    responses = uart.sendCommands(['GetCharger', 'GetState', 'GetErr'])
    chargerInfo = responses[0] if len(responses) > 0 else ""
    vacuumState = responses[1] if len(responses) > 1 else ""
    errorState  = responses[2] if len(responses) > 2 else ""

    if chargerInfo != "" and vacuumState != "" and errorState != "":
        chargerCvs = neatocommands.MultiLineCSV(chargerInfo)
        docked = "true" if (chargerCvs.get_value("ExtPwrPresent",0) == "1") else "false"
        charging = "true" if (chargerCvs.get_value("ChargingActive",0) == "1") else "false"
        battery = chargerCvs.get_value("FuelPercent",0)
        state = neatocommands.parseGetState(vacuumState)

        errorVal, errorMsg,  alertVal, alertMsg = neatocommands.parseGetErr(errorState)
        isError = neatocommands.isJsonErr(errorVal)
        isAlert = neatocommands.isJsonErr(alertVal)

    ret =  "HTTP/1.1 200 Ok\n"
    ret += "Content-Type: application/json\n\n"
    ret += '{{ "status": "{}", "alert": {}, "alert_msg": "{}", "error": {},"error_msg": "{}", "docked": {}, "battery": {},"charging": {} }}'.format( state, isAlert, alertMsg, isError, errorMsg, docked , battery, charging)
    return ret

def locate_cb(args, post_data):
    uart.playSound(20)
    return """HTTP/1.1 200 Ok\r
Content-Type: application/json\n\n
{}"""

def clean_cb(args, post_data):
    uart.startCleaningHouse()
    return """HTTP/1.1 200 Ok\r
Content-Type: application/json\n\n
{}"""

def stop_cb(args, post_data):
    uart.stopCleaningHouse()
    return """HTTP/1.1 200 Ok\r
Content-Type: application/json\n\n
{}"""

def base_cb(args, post_data):
    uart.sendCommand('SendToBase');
    return """HTTP/1.1 200 Ok\r
Content-Type: application/json\n\n
{}"""

def setSchedule_cb(args, post_data):
    try:
        data = ujson.loads(post_data)
        with open('/schedule.json', 'w') as f:
            ujson.dump(data, f)
        return """HTTP/1.1 200 Ok\r
Content-Type: application/json\n\n
{}"""
    except:
        return """HTTP/1.1 500 Internal server error\r
Content-Type: application/json\n\n
{}"""
    
def getSchedule_cb(args, post_data):
    return webserver.serve_file('/','schedule.json')

if __name__ == '__main__':
    ws = webserver.MicroWebServer()
    ws.add_route("/getstatus","GET",getStatus_cb)
    ws.add_route("/locate","POST",locate_cb)
    ws.add_route("/clean","POST",clean_cb)
    ws.add_route("/stop","POST",stop_cb)
    ws.add_route("/base","POST",base_cb)
    ws.add_route("/setschedule","POST",setSchedule_cb)
    ws.add_route("/getschedule","GET",getSchedule_cb)
    ws.add_route("/getposition","GET",getPosition_cb)
    ws.start(80)
