"""
Boot configuration for Window-Beacon.
Renames the CIRCUITPY drive to BEACON so you can
find it easily when multiple boards are connected.
"""

import storage

storage.remount("/", readonly=False)
m = storage.getmount("/")
m.label = "BEACON"
storage.remount("/", readonly=True)
