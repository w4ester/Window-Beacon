"""
Window-Beacon
Trying a more orange-red amber. Want something that
looks warm and inviting from the street.
"""

import time
import math
import board
import neopixel

pixels = neopixel.NeoPixel(board.NEOPIXEL, 10, brightness=0.3, auto_write=False)

# Orange-red -- more aggressive
AMBER = (255, 60, 0)

frame = 0
while True:
    t = (math.sin(frame * 0.05) + 1) / 2
    r = int(AMBER[0] * t)
    g = int(AMBER[1] * t)
    b = int(AMBER[2] * t)
    pixels.fill((r, g, b))
    pixels.show()
    frame += 1
    time.sleep(0.05)
