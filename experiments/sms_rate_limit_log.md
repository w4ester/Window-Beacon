# SMS Rate Limit Log

Twilio rate limits and what they actually mean for
a small community project.

## February - March 2020 -- No issues

Sending 5-10 test messages during development. No rate
limits hit. Everything works perfectly. I assumed this
would scale linearly. It does not.

## April 18, 2020 -- The surprise

Scaled to 15 households. Morning reminder goes out at 8am.
The scheduler sends messages in a loop:

    for household in households:
        sms_handler.send_reminder(household)

First 10 messages sent fine. Messages 11-15 started failing
with HTTP 429 errors. Twilio's rate limit.

### What the documentation says (across multiple pages):

1. **Per-second limit**: 1 message per second per phone number
   (the "from" number). This is documented on the messaging
   rate limits page.

2. **Per-number queue**: Twilio queues up to 4 hours of
   messages per number. This is documented on the message
   queuing page.

3. **Trial account daily limit**: The trial account has a
   daily message limit that is separate from the per-second
   limit. This is documented on the trial account page.

All three limits are real. They are documented on three
different pages. I found out about each one separately.

## April 18, 2020 -- The fix

Added a 2-second delay between outgoing messages:

    SEND_DELAY = 2.0  # seconds between sends

    def _rate_limit(self):
        elapsed = time.time() - self.last_send_time
        if elapsed < SEND_DELAY:
            time.sleep(SEND_DELAY - elapsed)
        self.last_send_time = time.time()

With 15 households and a 2-second delay, the full reminder
batch takes 30 seconds instead of 1 second. That is fine.
Nobody notices if their 8am reminder arrives at 8:00:02
instead of 8:00:00.

## May 2020 -- Trial account upgrade

Hit the daily message limit on the trial account. With
morning reminders + evening reminders + check-in confirmations
+ daily summaries, 15 households generate about 60-90 messages
per day. The trial limit was lower than that.

Upgraded to a paid account. About $1/month for this volume.
Worth it.

## Lesson

Twilio's rate limits are per-number, per-second, AND
per-day on trial accounts. The documentation mentions each
limit on different pages. Read all of them before scaling
past 10 households. A 2-second delay between sends fixes
the per-second limit trivially.
