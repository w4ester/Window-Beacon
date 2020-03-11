"""
Beacon Manager
Tracks connected CPX beacons and sends serial commands.

Each beacon is a CPX connected via USB to the Raspberry Pi.
The manager scans serial ports, tracks which beacons are
active, and sends commands (CHECKIN, ACTIVE, IDLE, WAVE).

Serial reliability notes:
  - USB disconnects happen after 3+ hours. Added reconnect logic.
  - Buffer overflow with rapid commands. Added 100ms delay between writes.
  - See experiments/serial_reliability_notes.md for the full story.
"""

import time
import json
import os

try:
    import serial
    import serial.tools.list_ports
    HAS_SERIAL = True
except ImportError:
    HAS_SERIAL = False
    print("  WARNING: pyserial not installed, beacon communication disabled")


# Minimum delay between serial writes (buffer overflow prevention)
SERIAL_DELAY = 0.1

# Mark beacon offline after this many seconds without response
OFFLINE_TIMEOUT = 300  # 5 minutes

STATE_FILE = os.path.join(os.path.dirname(__file__), '..', 'beacon_state.json')


class BeaconManager:

    def __init__(self):
        self.beacons = {}  # beacon_id -> {'port': str, 'serial': Serial, 'last_seen': float, 'status': str}
        self.last_write_time = 0

    def scan_ports(self):
        """Scan USB serial ports for connected CPX beacons."""
        if not HAS_SERIAL:
            return

        ports = serial.tools.list_ports.comports()
        for port in ports:
            # CPX shows up as Adafruit or with specific VID/PID
            if 'Adafruit' in (port.manufacturer or '') or \
               'CircuitPython' in (port.description or '') or \
               port.vid == 0x239A:  # Adafruit vendor ID

                beacon_id = port.serial_number or port.device
                if beacon_id not in self.beacons:
                    try:
                        ser = serial.Serial(port.device, 115200, timeout=1)
                        self.beacons[beacon_id] = {
                            'port': port.device,
                            'serial': ser,
                            'last_seen': time.time(),
                            'status': 'idle'
                        }
                        print(f"  Beacon found: {beacon_id} on {port.device}")
                    except Exception as e:
                        print(f"  Failed to connect to {port.device}: {e}")

        print(f"  Total beacons: {len(self.beacons)}")

    def _send_command(self, beacon_id, command):
        """Send a command to a specific beacon over serial."""
        if beacon_id not in self.beacons:
            return False

        beacon = self.beacons[beacon_id]

        # Rate limit serial writes to prevent buffer overflow
        elapsed = time.time() - self.last_write_time
        if elapsed < SERIAL_DELAY:
            time.sleep(SERIAL_DELAY - elapsed)

        try:
            beacon['serial'].write(f"{command}\n".encode())
            beacon['last_seen'] = time.time()
            self.last_write_time = time.time()
            return True
        except Exception as e:
            print(f"  Serial write failed for {beacon_id}: {e}")
            # Try to reconnect
            self._reconnect(beacon_id)
            return False

    def _reconnect(self, beacon_id):
        """Attempt to reconnect to a disconnected beacon."""
        if beacon_id not in self.beacons:
            return

        beacon = self.beacons[beacon_id]
        port = beacon['port']

        try:
            beacon['serial'].close()
        except Exception:
            pass

        try:
            beacon['serial'] = serial.Serial(port, 115200, timeout=1)
            beacon['last_seen'] = time.time()
            print(f"  Reconnected to beacon {beacon_id}")
        except Exception as e:
            print(f"  Reconnect failed for {beacon_id}: {e}")
            beacon['status'] = 'offline'

    def notify_checkin(self, beacon_id):
        """Notify a beacon that someone checked in."""
        if beacon_id:
            self._send_command(beacon_id, 'CHECKIN')

        # Also send ACTIVE to all beacons
        for bid in self.beacons:
            self.beacons[bid]['status'] = 'active'
            self._send_command(bid, 'ACTIVE')

    def trigger_wave(self):
        """Trigger a neighborhood wave across all beacons."""
        for beacon_id in self.beacons:
            self._send_command(beacon_id, 'WAVE')

    def check_timeouts(self):
        """Mark beacons as offline if no response recently."""
        now = time.time()
        for beacon_id, beacon in self.beacons.items():
            if now - beacon['last_seen'] > OFFLINE_TIMEOUT:
                if beacon['status'] != 'offline':
                    beacon['status'] = 'offline'
                    print(f"  Beacon {beacon_id} marked offline (timeout)")

    def count_active(self):
        """Count beacons that are not offline."""
        return sum(1 for b in self.beacons.values() if b['status'] != 'offline')

    def get_status(self):
        """Get status of all beacons."""
        result = []
        for beacon_id, beacon in self.beacons.items():
            result.append({
                'id': beacon_id,
                'port': beacon['port'],
                'status': beacon['status'],
                'last_seen': beacon['last_seen']
            })
        return result

    def save_state(self):
        """Save beacon state to file for recovery after restart."""
        state = {}
        for beacon_id, beacon in self.beacons.items():
            state[beacon_id] = {
                'port': beacon['port'],
                'status': beacon['status'],
                'last_seen': beacon['last_seen']
            }
        try:
            with open(STATE_FILE, 'w') as f:
                json.dump(state, f, indent=2)
            print(f"  Beacon state saved to {STATE_FILE}")
        except Exception as e:
            print(f"  Failed to save beacon state: {e}")
