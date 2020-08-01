# Twilio Webhook Notes

Getting Twilio webhooks to actually reach the server
was harder than it should have been.

## February 2020 -- Setup

### The sending side is easy

Sending an SMS through Twilio's Python SDK is exactly
as simple as their documentation says:

    client.messages.create(body="hello", from_=MY_NUMBER, to=THEIR_NUMBER)

Three lines. Message sent. Great.

### The receiving side is not

Twilio needs a public URL to POST incoming messages to.
The Flask server runs on the Pi on the local network.
The Pi does not have a public URL.

Options I tried:

1. **localhost:5000** -- obviously does not work. Twilio
   cannot reach my living room. I knew this but tried
   it anyway.

2. **ngrok** -- creates a tunnel from a public URL to
   localhost. Works! But:
   - Free tier URL changes every time ngrok restarts
   - Have to update the webhook URL in Twilio console
     every single time
   - Forgot to update it twice. Spent 30 minutes
     wondering why incoming SMS was not arriving.

3. **Port forwarding on router** -- forward port 5000
   from the public IP to the Pi's local IP.
   - Works and is persistent (no URL changes)
   - But: router restart wipes the port forwarding rules
   - After a power outage in April the whole thing broke
     and I did not realize for 2 days

## March 2020 -- Moved to Pi permanently

Stopped using ngrok. Set up port forwarding on the router.
Added the port forwarding config to setup_pi.sh as a
reminder note.

Static IP for the Pi on local network: 192.168.1.50
Port forward: external 5000 -> 192.168.1.50:5000

## April 2020 -- Router restart

Power outage. Router reset. Port forwarding gone.
No incoming SMS for 2 days before I noticed.

Added a startup check in app.py that verifies incoming
webhook connectivity. At least it prints a warning now.

## August 2020 -- Final working setup

1. Pi has static IP on local network
2. Router forwards port 5000 to Pi
3. Twilio webhook URL set to http://[public-ip]:5000/sms/webhook
4. app.py prints a reminder about port forwarding on startup

## Lesson

Twilio's SDK for sending is excellent. Their webhook setup
documentation assumes you already know about tunneling,
port forwarding, and DNS. You probably do not. Budget an
afternoon for webhook setup. Budget another afternoon for
when your router restarts.
