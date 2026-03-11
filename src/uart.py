from machine import UART, Pin
import time

# Initialize UART once globally to avoid re-initialization overhead
_uart2 = None

def _get_uart():
    global _uart2
    if _uart2 is None:
        _uart2 = UART(1)
        _uart2.init(115200, bits=8, parity=None, stop=1, timeout=100, tx=Pin(20), rx=Pin(21))
    return _uart2

def readAll():
    # Initialize UART2 with default pins for ESP32 Dev Kit C V2
    # TX=GPIO17, RX=GPIO16
    #uart2 = UART(2, baudrate=115200, tx=Pin(17), rx=Pin(16))
    uart2 = UART(1, baudrate=115200, tx=Pin(20), rx=Pin(21))
    uart2.init(115200, bits=8, parity=None, stop=1, timeout=1000)

    print("Reading from UART2 continuously... Press Ctrl+C to stop")

    try:
        while True:
            if uart2.any():
                data = uart2.read()
                if data:
                    print("Received:", data)
                    try:
                        print("Decoded:", data.decode('utf-8'))
                    except:
                        print("Raw bytes:", data)
            time.sleep(0.01)  # Small delay to prevent tight loop
    except KeyboardInterrupt:
        print("\nStopped reading from UART2")

def sendCommand(command):
    uart2 = _get_uart()

    # Clear any existing data in buffer
    uart2.read()

    # Add CR LF to command and convert to bytes if needed
    if isinstance(command, str):
        command_bytes = (command + '\r\n').encode('utf-8')
    else:
        command_bytes = command + b'\r\n'

    uart2.write(command_bytes)

    # Read all data until Control-Z (0x1A) or buffer is empty
    # Start reading immediately to prevent UART buffer overflow
    rxData = b''
    ctrl_z_found = False
    timeout_count = 0
    max_timeouts = 50  # Increased attempts but shorter sleep
    ctrl_z_pos = -1

    # Give a tiny delay for command to be sent
    time.sleep(0.005)

    while not ctrl_z_found and timeout_count < max_timeouts:
        if uart2.any():
            # Read all available data immediately to prevent buffer overflow
            chunk = uart2.read(uart2.any())
            if chunk:
                # Check if Control-Z is in the new chunk only
                ctrl_z_pos = chunk.find(b'\x1a')
                rxData += chunk
                if ctrl_z_pos != -1:
                    ctrl_z_found = True
                    break
            timeout_count = 0  # Reset timeout counter
        else:
            timeout_count += 1
        # Reduced sleep for faster response
        time.sleep(0.005)

    return rxData.decode("utf-8")

def sendCommands(commands):
    """Send multiple commands and return list of responses.
    More efficient than calling sendCommand multiple times."""
    uart2 = _get_uart()

    # Clear any existing data in buffer
    uart2.read()

    responses = []

    for command in commands:
        # Add CR LF to command and convert to bytes if needed
        if isinstance(command, str):
            command_bytes = (command + '\r\n').encode('utf-8')
        else:
            command_bytes = command + b'\r\n'

        uart2.write(command_bytes)

        # Read response
        rxData = b''
        ctrl_z_found = False
        timeout_count = 0
        max_timeouts = 50

        time.sleep(0.005)

        while not ctrl_z_found and timeout_count < max_timeouts:
            if uart2.any():
                chunk = uart2.read(uart2.any())
                if chunk:
                    ctrl_z_pos = chunk.find(b'\x1a')
                    rxData += chunk
                    if ctrl_z_pos != -1:
                        ctrl_z_found = True
                        break
                timeout_count = 0
            else:
                timeout_count += 1
            time.sleep(0.005)

        responses.append(rxData.decode("utf-8"))

    return responses

def getVersion():
    return sendCommand('GetVersion')

def playSound(sound_id=1):
    return sendCommand(f'PlaySound SoundID {sound_id}')

def startCleaningHouse():
    return sendCommand(f'Clean House')

def stopCleaningHouse():
    return sendCommand(f'Clean Stop')
