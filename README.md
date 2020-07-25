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

## Hardware

- **Beacon**: Adafruit Circuit Playground Express running CircuitPython 5.x
- **Server**: Raspberry Pi 3B+ or 4 running Flask
- **Connection**: USB cable (CPX gets power from Pi)

See parts_list.txt for full BOM. A 10-beacon neighborhood costs about $340 to start.

## Quick Start

```bash
bash setup_pi.sh
export TWILIO_ACCOUNT_SID=your_sid
export TWILIO_AUTH_TOKEN=your_token
export TWILIO_PHONE_NUMBER=+1234567890
source venv/bin/activate
python server/app.py
```

## How It Connects

- **Share-Your-Light** (2018) put NeoPixels on a wearable garment with scrolling messages. Window-Beacon puts NeoPixels in a windowsill with no message at all -- the light itself is the message.
- **SensorChat-Empathy** (2019) validated emotions before collecting data. Window-Beacon validates presence before asking for anything.
- **Smart Pillbox** (2017) reminded you to take your medication. Window-Beacon reminds your neighborhood you exist.
- **wf-chat** (2017) was my first conversational interface. SMS check-in is the simplest possible version -- one question, one answer.
