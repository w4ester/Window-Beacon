"""
Window-Beacon Server
Now with dashboard.
"""

import argparse
from flask import Flask, request, render_template
from sms import SMSHandler
from models import Database
from config import Config
from beacon_manager import BeaconManager
from dashboard import DashboardHelper
import random

app = Flask(__name__, template_folder='../web/templates', static_folder='../web/static')
db = Database()
beacons = BeaconManager()
dash = DashboardHelper(db)

@app.route('/')
def index():
    stats = dash.get_stats()
    households = db.get_households()
    return render_template('dashboard.html', stats=stats, households=households)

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
        print(f"  Unknown number: {from_number}")
        return sms.twiml_response("This number is not registered. Text SETUP to learn more.")

    if body.upper().strip() in ('HERE', 'OK', 'YEP', 'HI', 'PRESENT'):
        db.record_checkin(household['id'], body)
        beacons.notify_checkin(household.get('beacon_id'))
        return sms.twiml_response(sms.get_confirmation(household['name']))

    return sms.twiml_response(f"Hi {household['name']}. Reply HERE to check in.")

def main():
    parser = argparse.ArgumentParser(description='Window-Beacon Server')
    parser.add_argument('--port', type=int, default=5000)
    parser.add_argument('--debug', action='store_true')
    args = parser.parse_args()

    beacons.scan_ports()

    print()
    print("=" * 50)
    print("  Window-Beacon")
    print("=" * 50)
    print(f"  Port: {args.port}")
    print(f"  Households: {db.count_households()}")
    print(f"  Beacons: {beacons.count_active()}")
    print(f"  Dashboard: http://localhost:{args.port}/")
    print("=" * 50)

    app.run(host='0.0.0.0', port=args.port, debug=args.debug)

if __name__ == '__main__':
    main()

@app.route('/admin')
def admin():
    households = db.get_households()
    return render_template('admin.html', households=households)

@app.route('/admin/add', methods=['POST'])
def admin_add():
    name = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    if name and phone:
        db.add_household(name, phone)
    from flask import redirect, url_for
    return redirect(url_for('admin'))
