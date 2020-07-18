# Window-Beacon

Community presence signaling system. Circuit Playground Express beacons in windowsills pulse amber to signal "I am here." A Raspberry Pi Flask server coordinates beacons with SMS check-ins via Twilio, so participation works from any phone.

## Why This Exists

In early 2020 physical proximity collapsed overnight. Neighbors who used to see each other daily were suddenly invisible. Not everyone has a smartphone. Not everyone has internet. But almost everyone has a window, and almost everyone can send a text message.

Window-Beacon puts a soft amber glow in your windowsill that says one thing: I am here. You are not alone.

The tech is simple on purpose. An SMS check-in and a pulsing light. That is it.

## How It Works

### The Flow

1. **Morning reminder** -- Server sends SMS: "Good morning [name]. Reply HERE if you are around today."
2. **Check-in** -- Household replies: "HERE" (or OK, YEP, HI, PRESENT)
3. **Beacon activates** -- Server sends CHECKIN command to CPX. NeoPixels pulse amber heartbeat.
4. **Confirmation** -- Server responds: "Got it. Your beacon is glowing."
5. **Evening repeat** -- Same flow at 6pm.
6. **Daily summary** -- "Today 12 of 15 households checked in."

### The SMS System

The simplest possible conversational interface -- one text out, one text back. Works on flip phones, feature phones, any phone. No app to install. No account to create.

## Project Structure

```
beacon/
  code.py              CircuitPython main -- amber pulse, heartbeat, serial listener
  animations.py        NeoPixel animation helpers
  boot.py              Renames CIRCUITPY drive to BEACON

server/
  app.py               Flask server -- routes, startup, shutdown
  sms.py               Twilio SMS -- send reminders, receive check-ins
  scheduler.py         APScheduler -- morning and evening reminders
  beacon_manager.py    Serial communication with CPX beacons
  models.py            SQLite -- households, check-ins, SMS log
  config.py            Twilio credentials from env vars
  dashboard.py         Dashboard data helpers

web/
  templates/           Dashboard and admin HTML
  static/              Dark theme CSS with amber accents
```
