# Twilio Webhook Notes

## February 15, 2020

Problem: webhook not receiving requests.
Tried localhost -- does not work (of course).

Fix: installed ngrok, created tunnel to localhost:5000.
Updated Twilio console with ngrok URL.
Webhook is now receiving messages.

Note: ngrok URL changes on restart. Have to update
Twilio console every time. Annoying but works.
