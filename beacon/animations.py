"""
NeoPixel Animations for Window-Beacon

These are simpler than Share-Your-Light's scrolling text
animations. The beacon does not spell out a message -- it
IS the message. A steady amber glow that says "I am here."

All animations are non-blocking and frame-based.
Call once per loop iteration with an incrementing frame counter.
"""

import math
import time


def _lerp_color(color_a, color_b, t):
    """Linearly interpolate between two RGB colors.

    t=0 gives color_a, t=1 gives color_b.
    """
    r = int(color_a[0] + (color_b[0] - color_a[0]) * t)
    g = int(color_a[1] + (color_b[1] - color_a[1]) * t)
    b = int(color_a[2] + (color_b[2] - color_a[2]) * t)
    return (max(0, min(255, r)),
            max(0, min(255, g)),
            max(0, min(255, b)))


def amber_pulse(pixels, bright_color, dim_color, frame):
    """Smooth sine-wave breathing between bright and dim.

    2-second period. All pixels breathe together.
    This is the default "I am here" signal.
    """
    # Sine wave oscillation: 0.0 to 1.0
    t = (math.sin(frame * 0.05) + 1) / 2
    color = _lerp_color(dim_color, bright_color, t)
    pixels.fill(color)


def heartbeat(pixels, bright_color, dim_color, frame):
    """Double-pulse heartbeat pattern.

    Two quick bright flashes followed by a pause.
    Triggered when someone checks in -- a little burst
    of life in the window.
    """
    # Heartbeat timing: beat-beat-pause over ~2 seconds
    cycle = frame % 40  # 40 frames = ~2 seconds at 50ms/frame

    if cycle < 4:
        # First beat (bright)
        t = cycle / 4
        color = _lerp_color(dim_color, bright_color, t)
    elif cycle < 8:
        # First beat (fade)
        t = 1 - ((cycle - 4) / 4)
        color = _lerp_color(dim_color, bright_color, t)
    elif cycle < 12:
        # Brief pause
        color = dim_color
    elif cycle < 16:
        # Second beat (bright)
        t = (cycle - 12) / 4
        color = _lerp_color(dim_color, bright_color, t)
    elif cycle < 20:
        # Second beat (fade)
        t = 1 - ((cycle - 16) / 4)
        color = _lerp_color(dim_color, bright_color, t)
    else:
        # Long pause before next heartbeat
        color = dim_color

    pixels.fill(color)


def breathing_glow(pixels, dim_color, frame):
    """Very slow, dim breathing for idle mode.

    Slower than the active pulse. Just enough light to
    show the beacon is on but nobody has checked in yet.
    """
    # Slower sine wave: 4-second period
    t = (math.sin(frame * 0.025) + 1) / 2
    # Scale between off and dim
    r = int(dim_color[0] * t)
    g = int(dim_color[1] * t)
    b = int(dim_color[2] * t)
    pixels.fill((r, g, b))


def neighborhood_wave(pixels, color, frame):
    """Sequential light-up across the 10 NeoPixels.

    Each pixel lights up one at a time, creating a
    wave effect. Used when all beacons in the neighborhood
    pulse in sequence -- a coordinated heartbeat.
    """
    cycle = frame % 30  # 30 frames = ~1.5 seconds per wave
    active_pixel = int((cycle / 30) * 10)

    for i in range(10):
        if i == active_pixel:
            pixels[i] = color
        elif i == active_pixel - 1:
            # Trail: previous pixel at half brightness
            pixels[i] = (color[0] // 3, color[1] // 3, color[2] // 3)
        else:
            pixels[i] = (0, 0, 0)
