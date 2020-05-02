# Serial Reliability Notes

## May 2020

CPX serial over USB works fine for short sessions.
After 3+ hours, the connection silently dies.
No error, no exception -- just stops responding.

Trying:
1. Check if port is still open (it is)
2. USB power management settings on Pi
3. Reconnect logic with backoff
