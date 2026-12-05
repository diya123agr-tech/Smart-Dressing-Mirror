


import time
import serial
from serial.tools import list_ports
from ai_engine.state import state

BAUD = 9600
MANUAL_PORT = None


def find_port():
    if MANUAL_PORT:
        return MANUAL_PORT

    for p in list_ports.comports():
        description = f"{p.description} {p.manufacturer or ''}".lower()

        if any(k in description for k in (
            "arduino", "ch340", "usb-serial",
            "usb serial", "ftdi", "cp210"
        )):
            return p.device

    return None


class HardwareController:

    def __init__(self):
        self.ser = None
        port = find_port()

        if port:
            try:
                self.ser = serial.Serial(port, BAUD, timeout=1)
                time.sleep(2)
                print("Arduino connected on", port)

            except Exception as e:
                print("Arduino connection error:", e)
                print("Virtual mode mein chal raha hai.")
        else:
            print(
                "Arduino nahi mila. Available ports:",
                [p.device for p in list_ports.comports()]
            )
            print("Virtual mode mein chal raha hai.")

    def _send(self, cmd):
        print("Hardware:", cmd)

        if self.ser:
            try:
                self.ser.write((cmd + "\n").encode("utf-8"))
            except Exception as e:
                print("Arduino send error:", e)

    def light_on(self):
        state["light"] = True
        self._send("LIGHT_ON")

    def light_off(self):
        state["light"] = False
        self._send("LIGHT_OFF")

    def mirror_on(self):
        if not state["getting_ready"]:
            state["getting_ready"] = True
            state["getting_ready_start"] = time.monotonic()
            state["getting_ready_elapsed"] = 0
            state["getting_ready_next_alert"] = 60

        state["mirror"] = True
        self._send("MIRROR_ON")

    def mirror_off(self):
        state["mirror"] = False

        # Stop and reset the automatic timer
        state["getting_ready"] = False
        state["getting_ready_start"] = 0.0
        state["getting_ready_elapsed"] = 0
        state["getting_ready_next_alert"] = 60

        self._send("MIRROR_OFF")

    def brightness_up(self):
        state["brightness"] = min(100, state["brightness"] + 20)

    def brightness_down(self):
        state["brightness"] = max(20, state["brightness"] - 20)

    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            print("Arduino serial connection closed.")
