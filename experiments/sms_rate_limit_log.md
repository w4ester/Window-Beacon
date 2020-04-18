# SMS Rate Limit Log

## April 18, 2020

Scaled to 15 households. Morning reminder at 8am sends
messages in a loop. First 10 sent fine. Messages 11-15
failed with HTTP 429 errors.

Twilio rate limit: 1 message per second per number.
But the actual limit seems lower with queuing.

Need to add a delay between sends.
