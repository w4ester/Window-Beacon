"""
Window-Beacon Server
Flask + Twilio webhook.
"""

import argparse
from flask import Flask, request
from sms import SMSHandler
from models import Database
from config import Config

app = Flask(__name__)
db = Database()

@app.route('/')
def index():
    return f"Window-Beacon server. {db.count_households()} households registered."

@app.route('/sms/webhook', methods=['POST'])
def sms_webhook():
    from_number = request.form.get('From', '')
    body = request.form.get('Body', '').strip()
    print(f"  SMS from {from_number}: {body}")
    # For now just echo back
    sms = SMSHandler(Config.TWILIO_SID, Config.TWILIO_TOKEN, Config.TWILIO_NUMBER)
    return sms.twiml_response(f"Received: {body}")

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
