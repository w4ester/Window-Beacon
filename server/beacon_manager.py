"""
Beacon Manager -- serial communication with CPX.
"""

try:
    import serial
    import serial.tools.list_ports
    HAS_SERIAL = True
except ImportError:
    HAS_SERIAL = False

class BeaconManager:

    def __init__(self):
        self.beacons = {}

    def scan_ports(self):
        if not HAS_SERIAL:
            print("  pyserial not installed, skipping beacon scan")
            return
        ports = serial.tools.list_ports.comports()
        for port in ports:
            if 'Adafruit' in (port.manufacturer or '') or port.vid == 0x239A:
                bid = port.serial_number or port.device
                try:
                    ser = serial.Serial(port.device, 115200, timeout=1)
                    self.beacons[bid] = {'port': port.device, 'serial': ser, 'status': 'idle'}
                    print(f"  Beacon found: {bid} on {port.device}")
                except Exception as e:
                    print(f"  Failed: {port.device}: {e}")

    def notify_checkin(self, beacon_id):
        if beacon_id and beacon_id in self.beacons:
            try:
                self.beacons[beacon_id]['serial'].write(b"CHECKIN\n")
            except Exception as e:
                print(f"  Serial error: {e}")

    def count_active(self):
        return len(self.beacons)
