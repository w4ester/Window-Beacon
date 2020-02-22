"""
Window-Beacon Server
Check-in flow: reply HERE to confirm presence.
"""

import argparse
from flask import Flask, request
from sms import SMSHandler
from models import Database
from config import Config

app = Flask(__name__)
db = Database()

CONFIRMATIONS = [
    "Got it. Your beacon is glowing.",
    "Noted -- light is on for you today.",
    "You are here. Your neighbors can see.",
]

@app.route('/')
def index():
    return f"Window-Beacon server. {db.count_households()} households."

@app.route('/sms/webhook', methods=['POST'])
def sms_webhook():
    from_number = request.form.get('From', '')
    body = request.form.get('Body', '').strip()
    print(f"  SMS from {from_number}: {body}")

    sms = SMSHandler(Config.TWILIO_SID, Config.TWILIO_TOKEN, Config.TWILIO_NUMBER)
    household = db.get_household_by_phone(from_number)

    if household is None:
        if body.upper() == 'SETUP':
            return sms.twiml_response("Welcome to Window-Beacon. Ask your coordinator to add your number.")
        return sms.twiml_response("This number is not registered. Text SETUP to learn more.")

    upper = body.upper().strip()
    if upper in ('HERE', 'OK', 'YEP', 'HI', 'PRESENT'):
        import time, random
        db.record_checkin(household['id'], body)
        return sms.twiml_response(random.choice(CONFIRMATIONS))

    return sms.twiml_response(f"Hi {household['name']}. Reply HERE to check in.")

def main():
    parser = argparse.ArgumentParser(description='Window-Beacon Server')
    parser.add_argument('--port', type=int, default=5000)
    args = parser.parse_args()

    print()
    print("=" * 50)
    print("  Window-Beacon Server")
    print("=" * 50)
    print(f"  Port: {args.port}")
    print(f"  Households: {db.count_households()}")
    print("=" * 50)

    app.run(host='0.0.0.0', port=args.port)

if __name__ == '__main__':
    main()
