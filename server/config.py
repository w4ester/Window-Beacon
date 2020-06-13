"""
Configuration
Loads settings from environment variables.

Required env vars for SMS:
  TWILIO_ACCOUNT_SID
  TWILIO_AUTH_TOKEN
  TWILIO_PHONE_NUMBER

Optional:
  BEACON_MORNING_HOUR  (default: 8)
  BEACON_EVENING_HOUR  (default: 18)
"""

import os


class Config:
    # Twilio credentials -- always from environment, never hardcoded
    TWILIO_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')

    # Reminder schedule (24-hour format)
    MORNING_HOUR = int(os.environ.get('BEACON_MORNING_HOUR', '8'))
    EVENING_HOUR = int(os.environ.get('BEACON_EVENING_HOUR', '18'))

    # Quiet hours -- no SMS between these times
    QUIET_START = 21  # 9pm
    QUIET_END = 7     # 7am
