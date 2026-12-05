import sys
import time

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    print("pyserial install nahi hai. Ye chalao: pip install pyserial")
    sys.exit()

print("=== Arduino Check ===\n")

# 1. Saare COM ports dikhao
ports = list(list_ports.comports())

if not ports:
    print("X Koi COM port nahi mila.")
    print("  Matlab laptop ko Arduino dikh hi nahi raha.")
    print("  -> Cable badlo (data wala), doosra USB port try karo, CH340 driver install karo.")
    sys.exit()

print("Mile hue ports:")
for p in ports:
    print(f"  {p.device} : {p.description}")

# 2. Arduino jaisa port chuno
chosen = None
for p in ports:
    text = f"{p.description} {p.manufacturer or ''}".lower()
    if any(k in text for k in ("arduino", "ch340", "usb-serial", "usb serial", "ftdi", "cp210")):
        chosen = p.device
        break

if not chosen:
    chosen = ports[0].device
    print(f"\nArduino naam se nahi mila, {chosen} try kar raha hoon...")
else:
    print(f"\nArduino jaisa port mila: {chosen}")

# 3. Port kholo
try:
    ser = serial.Serial(chosen, 9600, timeout=2)
except Exception as e:
    print(f"\nX Port khula nahi: {e}")
    print("  -> Serial Monitor / Python / Arduino IDE ka upload band karo (port busy hoga).")
    print("  -> USB nikaal ke dobara lagao.")
    sys.exit()

print(f"OK Port {chosen} khul gaya.")
time.sleep(2)  # Arduino reset hone ka wait

# 4. Sketch ka jawab test karo
ser.reset_input_buffer()
ser.write(b"LIGHT_ON\n")
time.sleep(1)
reply = ser.readline().decode(errors="ignore").strip()

if reply == "OK":
    print("OK Arduino ne jawab diya: OK  (sketch sahi chal rahi hai)")
    print("\nRelay test: light ON...")
    time.sleep(2)
    ser.write(b"LIGHT_OFF\n")
    print("Relay test: light OFF")
    print("\nSab theek hai. Ab 'python -m ai_engine.intent_engine' chala sakte ho.")
else:
    print("! Port khula, par Arduino ne jawab nahi diya.")
    print("  Matlab connection hai, par sketch upload nahi hui ya purani sketch chal rahi hai.")
    print("  -> Sketch dobara upload karo (jisme Serial.println(\"OK\") ho).")

ser.close()