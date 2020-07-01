"""
SMS Handler
Twilio integration for check-in messages.

The simplest possible conversational interface --
one text out, one text back.

Check-in flow:
  1. Server sends: "Good morning [name]. Reply HERE if you are around today."
  2. Household replies: "HERE" (or OK, YEP, HI, PRESENT)
  3. Server responds: "Got it. Your beacon is glowing."
  4. Beacon pulses amber in the window.

That is the entire conversation. One question, one answer.
"""

import time
import random

from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse


# Rotate through these so it does not feel robotic
CONFIRMATIONS = [
    "Got it. Your beacon is glowing.",
    "Noted -- light is on for you today.",
    "You are here. Your neighbors can see.",
    "Beacon active. Thank you for checking in.",
    "Light is on. Someone sees you today.",
]

MORNING_TEMPLATES = [
    "Good morning {name}. Reply HERE if you are around today.",
    "Morning {name}. Text HERE to light your beacon.",
    "Hi {name}. Reply HERE and your window will glow for the neighborhood.",
]

EVENING_TEMPLATES = [
    "Evening check-in, {name}. Reply HERE if you are home tonight.",
    "Hi {name}. Text HERE to keep your beacon on this evening.",
]

# Rate limiting: minimum seconds between outgoing messages
SEND_DELAY = 2.0


class SMSHandler:

    def __init__(self, account_sid, auth_token, from_number):
        self.client = Client(account_sid, auth_token)
        self.from_number = from_number
        self.last_send_time = 0
        self.send_count = 0

    def _rate_limit(self):
        """Wait if sending too fast.

        Twilio allows ~1 msg/sec per number but we add
        margin to avoid hitting limits with 15+ households.
        """
        elapsed = time.time() - self.last_send_time
        if elapsed < SEND_DELAY:
            time.sleep(SEND_DELAY - elapsed)
        self.last_send_time = time.time()

    def send_reminder(self, to_number, household_name, time_of_day='morning'):
        """Send a check-in reminder to a household."""
        self._rate_limit()

        if time_of_day == 'evening':
            template = random.choice(EVENING_TEMPLATES)
        else:
            template = random.choice(MORNING_TEMPLATES)

        body = template.format(name=household_name)

        try:
            message = self.client.messages.create(
                body=body,
                from_=self.from_number,
                to=to_number
            )
            self.send_count += 1
            print(f"  SMS sent to {household_name}: {body[:40]}...")
            return True
        except Exception as e:
            print(f"  SMS failed to {household_name}: {e}")
            return False

    def send_daily_summary(self, to_number, name, checked_in, total):
        """Send end-of-day participation summary."""
        self._rate_limit()

        body = f"Today {checked_in} of {total} households checked in. Thank you {name} for being part of this."

        try:
            self.client.messages.create(
                body=body,
                from_=self.from_number,
                to=to_number
            )
            return True
        except Exception as e:
            print(f"  Summary SMS failed to {name}: {e}")
            return False

    def get_confirmation(self, household_name):
        """Get a check-in confirmation message."""
        return random.choice(CONFIRMATIONS)

    def twiml_response(self, message):
        """Create a TwiML response for Twilio webhook."""
        resp = MessagingResponse()
        resp.message(message)
        return str(resp)
