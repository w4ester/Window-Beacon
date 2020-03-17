"""
Window-Beacon -- Windowsill Presence Signal
Circuit Playground Express + Onboard NeoPixels

A soft amber glow in the window that says one thing:
I am here. You are not alone.

Hardware:
  - Adafruit Circuit Playground Express (CPX)
  - Onboard 10 NeoPixels (no external strip needed for basic mode)
  - Optional: external NeoPixel strip on A1 for brighter window display
  - Powered by USB from Raspberry Pi or battery pack

Serial commands from server:
  CHECKIN  -- someone checked in, trigger heartbeat
  ACTIVE   -- at least one household active today
  IDLE     -- no check-ins yet today
  WAVE     -- neighborhood wave (all beacons pulse in sequence)

CircuitPython 5.x -- drag this file onto BEACON drive.
"""

import time
import board
import neopixel
import analogio

try:
    import supervisor
    HAS_SERIAL = True
except ImportError:
    HAS_SERIAL = False

from animations import amber_pulse, heartbeat, breathing_glow, neighborhood_wave

# ============================================================
# Configuration
# ============================================================

# Onboard NeoPixels
pixels = neopixel.NeoPixel(board.NEOPIXEL, 10, brightness=0.3, auto_write=False)

# Light sensor for auto-brightness
light_sensor = analogio.AnalogIn(board.LIGHT)

# Amber palette -- the whole project lives in this color range
AMBER = (255, 140, 0)
WARM_AMBER = (255, 160, 40)
SOFT_AMBER = (200, 100, 0)
DIM_AMBER = (80, 40, 0)

# Brightness thresholds
DARK_THRESHOLD = 500     # below this = dark room/nighttime
BRIGHT_THRESHOLD = 30000  # above this = direct sunlight

# Modes
MODE_IDLE = "idle"
MODE_PULSE = "pulse"
MODE_HEARTBEAT = "heartbeat"
MODE_WAVE = "wave"

# ============================================================
# State
# ============================================================

current_mode = MODE_PULSE
frame = 0
last_mode_change = time.monotonic()
wave_start = 0


def auto_brightness():
    """Adjust NeoPixel brightness based on ambient light.

    In the dark the beacon glows brighter -- it needs to be
    visible from the street. In daylight it dims to save power
    and avoid washing out.
    """
    reading = light_sensor.value
    if reading < DARK_THRESHOLD:
        pixels.brightness = 0.6
    elif reading > BRIGHT_THRESHOLD:
        pixels.brightness = 0.1
    else:
        # Scale linearly between thresholds
        ratio = (reading - DARK_THRESHOLD) / (BRIGHT_THRESHOLD - DARK_THRESHOLD)
        pixels.brightness = 0.6 - (ratio * 0.5)


def check_serial():
    """Check for commands from the server over USB serial."""
    global current_mode, last_mode_change, wave_start

    if not HAS_SERIAL:
        return

    if supervisor.runtime.serial_bytes_available:
        try:
            command = input().strip().upper()
            print(f"[beacon] received: {command}")

            if command == "CHECKIN":
                current_mode = MODE_HEARTBEAT
                last_mode_change = time.monotonic()
                print(f"[beacon] switching to heartbeat mode")
            elif command == "ACTIVE":
                current_mode = MODE_PULSE
                print(f"[beacon] active -- steady pulse")
            elif command == "IDLE":
                current_mode = MODE_IDLE
                print(f"[beacon] idle -- dim glow")
            elif command == "WAVE":
                current_mode = MODE_WAVE
                wave_start = time.monotonic()
                print(f"[beacon] neighborhood wave starting")
            else:
                print(f"[beacon] unknown command: {command}")
        except Exception as e:
            print(f"[beacon] serial error: {e}")


def run_animation():
    """Run the current animation frame."""
    global current_mode, frame, wave_start

    if current_mode == MODE_PULSE:
        amber_pulse(pixels, AMBER, DIM_AMBER, frame)

    elif current_mode == MODE_HEARTBEAT:
        heartbeat(pixels, WARM_AMBER, DIM_AMBER, frame)
        # Return to pulse after 10 seconds
        if time.monotonic() - last_mode_change > 10:
            current_mode = MODE_PULSE
            print(f"[beacon] heartbeat done, back to pulse")

    elif current_mode == MODE_WAVE:
        neighborhood_wave(pixels, AMBER, frame)
        # Wave runs for 5 seconds then back to pulse
        if time.monotonic() - wave_start > 5:
            current_mode = MODE_PULSE
            print(f"[beacon] wave done, back to pulse")

    elif current_mode == MODE_IDLE:
        breathing_glow(pixels, DIM_AMBER, frame)

    pixels.show()
    frame += 1


# ============================================================
# Main loop
# ============================================================

print()
print("=" * 40)
print("  Window-Beacon")
print("  Amber presence signal")
print("=" * 40)
print()

while True:
    auto_brightness()
    check_serial()
    run_animation()
    time.sleep(0.05)
