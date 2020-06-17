# Serial Reliability Notes

CPX serial communication over USB -- what works,
what does not, and what I learned.

## January - February 2020 -- Works fine

During development, serial communication between the Pi
and the CPX was reliable. Sessions were short (10-30 minutes),
commands were infrequent, everything just worked.

## May 2020 -- The 3-hour problem

After running the beacon continuously for 3+ hours, the
serial connection would silently die. No error, no exception,
just... nothing. The CPX kept running its animation loop
but stopped responding to serial commands.

### What I tried:

1. **Checking if the serial port was still open** -- it was.
   The OS still showed the port. The CPX was still powered.
   But read/write operations returned nothing or timed out.

2. **USB power management** -- the Pi was putting the USB
   port to sleep after inactivity. Added a udev rule to
   disable USB autosuspend:

   echo -1 > /sys/bus/usb/devices/*/power/autosuspend

   This helped with the disconnect frequency but did not
   eliminate it entirely.

3. **Reconnect logic** -- added exponential backoff reconnect
   in beacon_manager.py. Close the serial object, wait,
   reopen the port. This handles the disconnect gracefully
   but the 5-10 second reconnect gap means a missed check-in
   notification occasionally.

## June 2020 -- Buffer overflow

Discovered a different problem: sending commands too rapidly
caused the CPX's serial buffer to overflow. The CPX's
CircuitPython serial buffer is small (64 bytes?). If you
send CHECKIN\n ACTIVE\n WAVE\n in rapid succession, the
buffer fills up and characters get dropped.

### Fix:

Added a 100ms delay between serial writes in beacon_manager.py.
SERIAL_DELAY = 0.1 seconds. Checks elapsed time since last
write before sending.

This fixed the buffer overflow completely.

## June 2020 -- Permission denied

Occasional "permission denied" error on /dev/ttyACM0 after
the Pi wakes from sleep. The serial port exists but the
user does not have permission to access it.

### Fix:

Added the pi user to the dialout group:

    sudo usermod -a -G dialout pi

This fixed the permission issue after reboot.

## Summary of fixes

1. Disable USB autosuspend: prevents most disconnects
2. Reconnect logic with exponential backoff: handles remaining disconnects
3. 100ms delay between serial writes: prevents buffer overflow
4. Add user to dialout group: prevents permission denied

## Lesson

USB serial is fine for development. For always-on deployment,
add reconnect logic from day one. Do not wait until hour 3
of a demo to discover your serial connection is not permanent.
