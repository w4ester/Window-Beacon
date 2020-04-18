"""
SMS Handler
Send reminders and receive check-ins through Twilio.
"""

import time
import random
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse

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

class SMSHandler:

    def __init__(self, account_sid, auth_token, from_number):
        self.client = Client(account_sid, auth_token)
        self.from_number = from_number
        self.last_send_time = 0
        self.send_count = 0

    def send_reminder_old(self, to_number, household_name, time_of_day='morning'):
        if time_of_day == 'evening':
            body = random.choice(EVENING_TEMPLATES).format(name=household_name)
        else:
            body = random.choice(MORNING_TEMPLATES).format(name=household_name)
        try:
            self.client.messages.create(body=body, from_=self.from_number, to=to_number)
            print(f"  SMS sent to {household_name}")
            return True
        except Exception as e:
            print(f"  SMS failed to {household_name}: {e}")
            return False

    def get_confirmation(self, household_name):
        return random.choice(CONFIRMATIONS)

    def twiml_response(self, message):
        resp = MessagingResponse()
        resp.message(message)
        return str(resp)

    def _rate_limit(self):
        """Wait if sending too fast."""
        SEND_DELAY = 2.0
        elapsed = time.time() - self.last_send_time
        if elapsed < SEND_DELAY:
            time.sleep(SEND_DELAY - elapsed)
        self.last_send_time = time.time()

    def send_reminder(self, to_number, household_name, time_of_day='morning'):
        self._rate_limit()
        if time_of_day == 'evening':
            body = random.choice(EVENING_TEMPLATES).format(name=household_name)
        else:
            body = random.choice(MORNING_TEMPLATES).format(name=household_name)
        try:
            self.client.messages.create(body=body, from_=self.from_number, to=to_number)
            self.send_count += 1
            print(f"  SMS sent to {household_name}")
            return True
        except Exception as e:
            print(f"  SMS failed to {household_name}: {e}")
            return False
