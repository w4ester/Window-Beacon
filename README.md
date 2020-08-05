# Window-Beacon

Community presence signaling system. Circuit Playground Express beacons in windowsills pulse amber to signal "I am here." A Raspberry Pi Flask server coordinates beacons with SMS check-ins via Twilio, so participation works from any phone.

## Why This Exists

In early 2020 physical proximity collapsed overnight. Neighbors who used to see each other daily were suddenly invisible. Not everyone has a smartphone. Not everyone has internet. But almost everyone has a window, and almost everyone can send a text message.

Window-Beacon puts a soft amber glow in your windowsill that says one thing: I am here. You are not alone.

The tech is simple on purpose. An SMS check-in and a pulsing light. That is it.

## How It Works

### The Flow

1. **Morning reminder** -- Server sends SMS: "Good morning [name]. Reply HERE if you are around today."
2. **Check-in** -- Household replies: "HERE" (or OK, YEP, HI, PRESENT -- anything affirmative)
3. **Beacon activates** -- Server sends CHECKIN command to CPX over USB serial. NeoPixels pulse amber heartbeat.
4. **Confirmation** -- Server responds: "Got it. Your beacon is glowing."
5. **Evening repeat** -- Same flow at 6pm.
6. **Daily summary** -- "Today 12 of 15 households checked in. Thank you for being part of this."

### The Beacon

Adafruit Circuit Playground Express with 10 onboard NeoPixels. Four modes:

- **Pulse** (default) -- smooth sine-wave breathing in amber. The "I am here" signal.
- **Heartbeat** -- double-pulse triggered by check-in. A burst of life in the window.
- **Wave** -- sequential light-up across all 10 pixels. Neighborhood-wide pulse.
- **Idle** -- very slow, dim breathing. Beacon is on but nobody checked in yet.

Auto-brightness adjusts based on ambient light. At night the beacon glows brighter because it needs to be visible from the street. In daylight it dims to save power.

### The SMS System

The simplest possible conversational interface -- one text out, one text back. Works on flip phones, feature phones, any phone that can send a text. No app to install. No account to create. No internet required on the user's end.

Twilio handles delivery. APScheduler handles timing. Quiet hours prevent 2am notifications (learned this the hard way).

### The Dashboard

Flask web dashboard on the Pi showing:
- How many households checked in today
- Which beacons are active, idle, or offline
- Recent check-in history
- Admin page for managing households

## Project Structure

```
beacon/
  code.py              CircuitPython main -- amber pulse, heartbeat, serial listener
  animations.py        NeoPixel animation helpers
  boot.py              Renames CIRCUITPY drive to BEACON

server/
  app.py               Flask server -- routes, startup, shutdown handler
  sms.py               Twilio SMS -- send reminders, receive check-ins
  scheduler.py         APScheduler -- morning and evening reminders
  beacon_manager.py    Serial communication with connected CPX beacons
  models.py            SQLite -- households, check-ins, SMS log
  config.py            Twilio credentials from env vars
  dashboard.py         Dashboard data helpers

web/
  templates/           Dashboard and admin HTML (Jinja2)
  static/              Dark theme CSS with amber accents

docs/
  build_guide.txt      Hardware assembly and windowsill mounting
  sms_flow.txt         SMS check-in flow documentation

experiments/
  twilio_webhook_notes.md    Getting webhooks to reach the Pi
  serial_reliability_notes.md USB serial flakiness and fixes
  sms_rate_limit_log.md      Twilio rate limit surprises
```

## Hardware

- **Beacon**: Adafruit Circuit Playground Express (CPX) running CircuitPython 5.x
- **Server**: Raspberry Pi 3B+ or 4 running Flask
- **Connection**: USB cable (CPX gets power from Pi)
- **Optional**: NeoPixel strip on CPX pin A1 for brighter window display

See `parts_list.txt` for full BOM with prices. A 10-beacon neighborhood costs about $340 to start and $1.75/month for Twilio.

## Quick Start

```bash
# On the Pi:
bash setup_pi.sh

# Set Twilio credentials
export TWILIO_ACCOUNT_SID=your_sid
export TWILIO_AUTH_TOKEN=your_token
export TWILIO_PHONE_NUMBER=+1234567890

# Start server
source venv/bin/activate
python server/app.py

# On the CPX:
# Copy beacon/code.py, beacon/animations.py, beacon/boot.py
# to the CIRCUITPY (or BEACON) drive

# Then plug CPX into Pi via USB
```

## How It Connects

- **Share-Your-Light** (2018) put NeoPixels on a wearable garment with scrolling messages. Window-Beacon puts NeoPixels in a windowsill with no message at all -- the light itself is the message. Visible signaling evolved from wearable to architectural.
- **SensorChat-Empathy** (2019) validated emotions before collecting barrier data. Window-Beacon validates presence before asking for anything. Both projects put the human experience first.
- **Smart Pillbox** (2017) reminded you to take your medication. Window-Beacon reminds your neighborhood you exist. Both are systems that care.
- **wf-chat** (2017) was my first attempt at a conversational interface -- ChatterBot pattern matching. The SMS check-in is the simplest possible conversation: one question, one answer. Sometimes the most advanced interface is the most minimal one.

## What I Learned

1. Presence is the simplest thing to signal and the hardest to maintain. A light in a window means nothing until someone checks in every morning.
2. SMS is the most inclusive interface. It works on every phone sold in the last 20 years. No app, no account, no internet on the user end.
3. Twilio rate limits are real and poorly documented for small projects. The per-second, per-number, and per-day limits are on three different documentation pages.
4. CPX serial communication is reliable for 10-minute demos. For 24/7 deployment, add reconnect logic from day one.
5. f-strings are worth the migration. Moving from `.format()` to f-strings made every print statement more readable. Should have switched sooner.
6. Auto-brightness matters. A beacon that washes out in sunlight or blinds you at night is not a beacon -- it is a nuisance.
7. A beacon that nobody checks in for is worse than no beacon at all. An empty signal is a reminder of absence, not presence. The SMS system exists because the light alone is not enough.
8. The tech is 10% of this project. The neighborhood is 90%.

## Dependencies

- Python 3.8+
- Flask 1.1.2
- Twilio 6.26.0
- APScheduler 3.6.3
- pyserial 3.4
- CircuitPython 5.x (on CPX -- not a pip dependency)
