"""
Window-Beacon
Warm amber -- 255,140,0 feels right. Not red-hot,
not pale yellow. Like a candle.
"""

import time
import math
import board
import neopixel

pixels = neopixel.NeoPixel(board.NEOPIXEL, 10, brightness=0.3, auto_write=False)

# This is the one -- warm amber like a candle
AMBER = (255, 140, 0)
DIM_AMBER = (80, 40, 0)

def amber_pulse(frame):
    t = (math.sin(frame * 0.05) + 1) / 2
    r = int(DIM_AMBER[0] + (AMBER[0] - DIM_AMBER[0]) * t)
    g = int(DIM_AMBER[1] + (AMBER[1] - DIM_AMBER[1]) * t)
    b = int(DIM_AMBER[2] + (AMBER[2] - DIM_AMBER[2]) * t)
    pixels.fill((r, g, b))

frame = 0
while True:
    amber_pulse(frame)
    pixels.show()
    frame += 1
    time.sleep(0.05)
