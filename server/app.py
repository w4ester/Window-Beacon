"""
Window-Beacon Server
Flask application coordinating beacons and SMS check-ins.

Runs on a Raspberry Pi. Receives Twilio webhooks for incoming
SMS, sends scheduled check-in reminders, tracks beacon status,
and serves a web dashboard showing neighborhood activity.

Usage:
    python server/app.py
    python server/app.py --port 5000 --debug
"""

import os
import sys
import argparse
import signal
import time
from flask import Flask, render_template, request, jsonify, redirect, url_for

from sms import SMSHandler
from beacon_manager import BeaconManager
from models import Database
from scheduler import setup_scheduler
from config import Config
from dashboard import DashboardHelper


app = Flask(__name__,
            template_folder='../web/templates',
            static_folder='../web/static')

db = Database()
sms_handler = None  # initialized in main() after config check
beacons = BeaconManager()
dash = DashboardHelper(db)


# ============================================================
# Routes
# ============================================================

@app.route('/')
def index():
    """Neighborhood dashboard."""
    stats = dash.get_stats()
    checkins = db.get_recent_checkins(limit=20)
    households = db.get_households()
    return render_template('dashboard.html',
                           stats=stats,
                           checkins=checkins,
                           households=households)


@app.route('/admin')
def admin():
    """Admin page for managing households."""
    households = db.get_households()
    sms_log = db.get_sms_log(limit=50)
    return render_template('admin.html',
                           households=households,
                           sms_log=sms_log)


@app.route('/admin/add', methods=['POST'])
def admin_add_household():
    """Add a new household."""
    name = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    if name and phone:
        db.add_household(name, phone)
        print(f"  Added household: {name} ({phone})")
    return redirect(url_for('admin'))


@app.route('/admin/remove/<int:household_id>', methods=['POST'])
def admin_remove_household(household_id):
    """Remove a household."""
    db.remove_household(household_id)
    return redirect(url_for('admin'))


@app.route('/sms/webhook', methods=['POST'])
def sms_webhook():
    """Twilio webhook for incoming SMS messages."""
    from_number = request.form.get('From', '')
    body = request.form.get('Body', '').strip()

    print(f"  SMS from {from_number}: {body}")

    # Look up household
    household = db.get_household_by_phone(from_number)

    if household is None:
        # Unknown number
        if body.upper() == 'SETUP':
            response_text = ("Welcome to Window-Beacon. "
                             "Ask your neighborhood coordinator "
                             "to add your number.")
        else:
            response_text = ("This number is not registered with "
                             "Window-Beacon. Text SETUP to learn more.")
        db.log_sms(from_number, body, response_text, 'unknown')
        return sms_handler.twiml_response(response_text)

    # Handle known household
    upper_body = body.upper().strip()

    if upper_body in ('STOP', 'QUIT', 'CANCEL'):
        # Twilio handles STOP automatically but we track it too
        db.opt_out_household(household['id'])
        print(f"  {household['name']} opted out")
        db.log_sms(from_number, body, '[opted out]', 'opt_out')
        return '', 204

    if upper_body in ('JOIN', 'START', 'YES'):
        if household.get('opted_out'):
            db.opt_in_household(household['id'])
            response_text = f"Welcome back, {household['name']}. You will receive check-in reminders again."
            db.log_sms(from_number, body, response_text, 'rejoin')
            return sms_handler.twiml_response(response_text)

    if upper_body in ('HERE', 'OK', 'YEP', 'YUP', 'PRESENT', 'HI'):
        # Check-in!
        db.record_checkin(household['id'], body)
        beacons.notify_checkin(household.get('beacon_id'))
        response_text = sms_handler.get_confirmation(household['name'])
        db.log_sms(from_number, body, response_text, 'checkin')
        return sms_handler.twiml_response(response_text)

    # Unrecognized but from a known household
    response_text = f"Hi {household['name']}. Reply HERE to check in, or STOP to opt out."
    db.log_sms(from_number, body, response_text, 'unknown_command')
    return sms_handler.twiml_response(response_text)


@app.route('/api/status')
def api_status():
    """Beacon and check-in status as JSON."""
    stats = dash.get_stats()
    return jsonify(stats)


@app.route('/api/checkins')
def api_checkins():
    """Recent check-ins as JSON."""
    checkins = db.get_recent_checkins(limit=50)
    return jsonify(checkins)


# ============================================================
# Shutdown handler
# ============================================================

def graceful_shutdown(signum, frame):
    """Save beacon state on ctrl-c."""
    print()
    print("  Shutting down Window-Beacon server...")
    beacons.save_state()
    print("  Beacon state saved. Goodbye.")
    sys.exit(0)


# ============================================================
# Main
# ============================================================

def main():
    parser = argparse.ArgumentParser(
        description='Window-Beacon -- neighborhood presence server')
    parser.add_argument('--port', type=int, default=5000,
                        help='server port (default: 5000)')
    parser.add_argument('--debug', action='store_true',
                        help='enable debug mode')
    parser.add_argument('--no-sms', action='store_true',
                        help='run without Twilio (dashboard only)')
    args = parser.parse_args()

    # Check Twilio credentials
    if not args.no_sms:
        if not Config.TWILIO_SID or not Config.TWILIO_TOKEN:
            print()
            print("  ERROR: Twilio credentials not set.")
            print("  Set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN")
            print("  environment variables, or run with --no-sms")
            print()
            sys.exit(1)

        global sms_handler
        sms_handler = SMSHandler(
            Config.TWILIO_SID,
            Config.TWILIO_TOKEN,
            Config.TWILIO_NUMBER
        )

        # Start check-in reminder scheduler
        scheduler = setup_scheduler(sms_handler, db)
        scheduler.start()
        print("  Scheduler started")

    # Register shutdown handler
    signal.signal(signal.SIGINT, graceful_shutdown)
    signal.signal(signal.SIGTERM, graceful_shutdown)

    # Start beacons
    beacons.scan_ports()

    print()
    print("=" * 50)
    print("  Window-Beacon")
    print("=" * 50)
    print()
    print(f"  Port:            {args.port}")
    print(f"  Households:      {db.count_households()}")
    print(f"  Active beacons:  {beacons.count_active()}")
    print(f"  SMS enabled:     {not args.no_sms}")
    print()
    print(f"  Dashboard: http://localhost:{args.port}/")
    print(f"  Admin:     http://localhost:{args.port}/admin")
    print()
    print("=" * 50)

    app.run(host='0.0.0.0', port=args.port, debug=args.debug)


if __name__ == '__main__':
    main()
