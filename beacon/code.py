"""
Window-Beacon
Amber pulse + heartbeat with auto-brightness.
"""

import time
import math
import board
import neopixel
import analogio
from digitalio import DigitalInOut, Direction, Pull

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
mode = MODE_PULSE

def _lerp(a, b, t):
    return (int(a[0]+(b[0]-a[0])*t), int(a[1]+(b[1]-a[1])*t), int(a[2]+(b[2]-a[2])*t))

def auto_brightness():
    reading = light_sensor.value
    if reading < DARK_THRESHOLD:
        pixels.brightness = 0.6
    elif reading > BRIGHT_THRESHOLD:
        pixels.brightness = 0.1
    else:
        ratio = (reading - DARK_THRESHOLD) / (BRIGHT_THRESHOLD - DARK_THRESHOLD)
        pixels.brightness = 0.6 - (ratio * 0.5)

def amber_pulse(frame):
    t = (math.sin(frame * 0.05) + 1) / 2
    pixels.fill(_lerp(DIM_AMBER, AMBER, t))

def heartbeat(frame):
    cycle = frame % 40
    if cycle < 4:
        pixels.fill(_lerp(DIM_AMBER, WARM_AMBER, cycle/4))
    elif cycle < 8:
        pixels.fill(_lerp(DIM_AMBER, WARM_AMBER, 1-(cycle-4)/4))
    elif cycle < 12:
        pixels.fill(DIM_AMBER)
    elif cycle < 16:
        pixels.fill(_lerp(DIM_AMBER, WARM_AMBER, (cycle-12)/4))
    elif cycle < 20:
        pixels.fill(_lerp(DIM_AMBER, WARM_AMBER, 1-(cycle-16)/4))
    else:
        pixels.fill(DIM_AMBER)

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
        amber_pulse(frame)
    else:
        heartbeat(frame)
    pixels.show()
    frame += 1
    time.sleep(0.05)
