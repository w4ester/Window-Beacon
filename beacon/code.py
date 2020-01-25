"""
Window-Beacon
Using animations module now.
"""

import time
import math
import board
import neopixel
import analogio
from digitalio import DigitalInOut, Direction, Pull
from animations import amber_pulse, heartbeat, breathing_glow

pixels = neopixel.NeoPixel(board.NEOPIXEL, 10, brightness=0.3, auto_write=False)
button_a = DigitalInOut(board.BUTTON_A)
button_a.direction = Direction.INPUT
button_a.pull = Pull.DOWN
light_sensor = analogio.AnalogIn(board.LIGHT)

AMBER = (255, 140, 0)
WARM_AMBER = (255, 160, 40)
DIM_AMBER = (80, 40, 0)
DARK_THRESHOLD = 500
BRIGHT_THRESHOLD = 30000

MODE_PULSE = "pulse"
MODE_HEARTBEAT = "heartbeat"
MODE_IDLE = "idle"
mode = MODE_PULSE

def auto_brightness():
    reading = light_sensor.value
    if reading < DARK_THRESHOLD:
        pixels.brightness = 0.6
    elif reading > BRIGHT_THRESHOLD:
        pixels.brightness = 0.1
    else:
        ratio = (reading - DARK_THRESHOLD) / (BRIGHT_THRESHOLD - DARK_THRESHOLD)
        pixels.brightness = 0.6 - (ratio * 0.5)

frame = 0
last_button = False

print()
print("=" * 40)
print("  Window-Beacon")
print("=" * 40)

while True:
    auto_brightness()
    pressed = button_a.value
    if pressed and not last_button:
        mode = MODE_HEARTBEAT if mode == MODE_PULSE else MODE_PULSE
        print(f"  Mode: {mode}")
    last_button = pressed

    if mode == MODE_PULSE:
        amber_pulse(pixels, AMBER, DIM_AMBER, frame)
    elif mode == MODE_HEARTBEAT:
        heartbeat(pixels, WARM_AMBER, DIM_AMBER, frame)
    elif mode == MODE_IDLE:
        breathing_glow(pixels, DIM_AMBER, frame)
    pixels.show()
    frame += 1
    time.sleep(0.05)
