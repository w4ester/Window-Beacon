"""
Window-Beacon
Amber pulse + heartbeat double-pulse animation.
Button A switches between modes.
"""

import time
import math
import board
import neopixel
from digitalio import DigitalInOut, Direction, Pull

pixels = neopixel.NeoPixel(board.NEOPIXEL, 10, brightness=0.3, auto_write=False)

button_a = DigitalInOut(board.BUTTON_A)
button_a.direction = Direction.INPUT
button_a.pull = Pull.DOWN

AMBER = (255, 140, 0)
WARM_AMBER = (255, 160, 40)
DIM_AMBER = (80, 40, 0)

MODE_PULSE = "pulse"
MODE_HEARTBEAT = "heartbeat"
mode = MODE_PULSE

def _lerp(a, b, t):
    return (int(a[0]+(b[0]-a[0])*t), int(a[1]+(b[1]-a[1])*t), int(a[2]+(b[2]-a[2])*t))

def amber_pulse(frame):
    t = (math.sin(frame * 0.05) + 1) / 2
    pixels.fill(_lerp(DIM_AMBER, AMBER, t))

def heartbeat(frame):
    cycle = frame % 20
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
while True:
    pressed = button_a.value
    if pressed and not last_button:
        mode = MODE_HEARTBEAT if mode == MODE_PULSE else MODE_PULSE
        print(f"Mode: {mode}")
    last_button = pressed

    if mode == MODE_PULSE:
        amber_pulse(frame)
    else:
        heartbeat(frame)
    pixels.show()
    frame += 1
    time.sleep(0.05)
