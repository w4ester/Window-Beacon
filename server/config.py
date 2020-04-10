"""
Configuration
"""

import os

class Config:
    TWILIO_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')

    MORNING_HOUR = int(os.environ.get('BEACON_MORNING_HOUR', '8'))
    EVENING_HOUR = int(os.environ.get('BEACON_EVENING_HOUR', '18'))

    # Quiet hours -- no outgoing SMS between these times
    # Learned this the hard way when someone texted at 2am
    QUIET_START = 21  # 9pm
    QUIET_END = 7     # 7am
