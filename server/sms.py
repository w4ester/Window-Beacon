"""
SMS Handler -- first test
Send a simple SMS through Twilio.
"""

from twilio.rest import Client

class SMSHandler:

    def __init__(self, account_sid, auth_token, from_number):
        self.client = Client(account_sid, auth_token)
        self.from_number = from_number

    def send_message(self, to_number, body):
        message = self.client.messages.create(
            body=body,
            from_=self.from_number,
            to=to_number
        )
        print(f"  SMS sent: {message.sid}")
        return message
