"""
NeoPixel Animations for Window-Beacon
"""

import math

def _lerp(a, b, t):
    return (int(a[0]+(b[0]-a[0])*t), int(a[1]+(b[1]-a[1])*t), int(a[2]+(b[2]-a[2])*t))

def amber_pulse(pixels, bright, dim, frame):
    t = (math.sin(frame * 0.05) + 1) / 2
    pixels.fill(_lerp(dim, bright, t))

def heartbeat(pixels, bright, dim, frame):
    cycle = frame % 40
    if cycle < 4:
        pixels.fill(_lerp(dim, bright, cycle/4))
    elif cycle < 8:
        pixels.fill(_lerp(dim, bright, 1-(cycle-4)/4))
    elif cycle < 12:
        pixels.fill(dim)
    elif cycle < 16:
        pixels.fill(_lerp(dim, bright, (cycle-12)/4))
    elif cycle < 20:
        pixels.fill(_lerp(dim, bright, 1-(cycle-16)/4))
    else:
        pixels.fill(dim)

def breathing_glow(pixels, dim, frame):
    t = (math.sin(frame * 0.025) + 1) / 2
    r = int(dim[0] * t)
    g = int(dim[1] * t)
    b = int(dim[2] * t)
    pixels.fill((r, g, b))
