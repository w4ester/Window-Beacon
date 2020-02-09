"""
Configuration -- Twilio credentials from environment.
"""

import os

class Config:
    TWILIO_SID = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER', '')
