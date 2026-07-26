import serial
import time
import sys

port = '/dev/cu.usbserial-0001'
baud = 115200

print(f"Connecting to {port} at {baud}...")
try:
    ser = serial.Serial(port, baud, timeout=1)
    
    # Toggle DTR/RTS to reset the ESP32 and capture the boot logs
    print("Resetting ESP32...")
    ser.setDTR(False)
    ser.setRTS(False)
    time.sleep(0.5)
    ser.setDTR(True)
    ser.setRTS(True)
    
    print("Reading serial logs for 6 seconds:\n")
    start_time = time.time()
    while time.time() - start_time < 6:
        if ser.in_waiting > 0:
            line = ser.readline().decode('utf-8', errors='ignore')
            print(line, end='')
            sys.stdout.flush()
        else:
            time.sleep(0.01)
    ser.close()
    print("\n\nDone reading serial.")
except Exception as e:
    print(f"Error: {e}")
