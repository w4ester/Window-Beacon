"""
Check-in Reminder Scheduler

Uses APScheduler to send automated SMS reminders
at configured times. Morning and evening check-ins.

Quiet hours: no reminders between 9pm and 7am.
Learned this the hard way when someone texted at 2am.
"""

from apscheduler.schedulers.background import BackgroundScheduler
from config import Config


def send_reminders(sms_handler, db, time_of_day='morning'):
    """Send check-in reminders to all active households."""
    households = db.get_active_households()
    sent = 0
    skipped = 0

    print()
    print(f"  Sending {time_of_day} reminders to {len(households)} households...")

    for household in households:
        if household.get('opted_out'):
            skipped += 1
            continue

        success = sms_handler.send_reminder(
            household['phone'],
            household['name'],
            time_of_day
        )
        if success:
            sent += 1
        else:
            skipped += 1

    print(f"  Sent: {sent}, Skipped: {skipped}")


def send_daily_summary(sms_handler, db):
    """Send end-of-day participation summary."""
    stats = db.get_today_stats()
    households = db.get_active_households()

    print()
    print(f"  Sending daily summary: {stats['checked_in']} of {stats['total']} checked in")

    for household in households:
        if household.get('opted_out'):
            continue
        sms_handler.send_daily_summary(
            household['phone'],
            household['name'],
            stats['checked_in'],
            stats['total']
        )


def setup_scheduler(sms_handler, db):
    """Create and configure the reminder scheduler.

    Morning reminder at 8am, evening at 6pm.
    Daily summary at 8:30pm.
    All times in server local timezone.
    """
    scheduler = BackgroundScheduler()

    # Morning check-in
    scheduler.add_job(
        send_reminders,
        'cron',
        hour=Config.MORNING_HOUR,
        minute=0,
        args=[sms_handler, db, 'morning'],
        id='morning_reminder'
    )

    # Evening check-in
    scheduler.add_job(
        send_reminders,
        'cron',
        hour=Config.EVENING_HOUR,
        minute=0,
        args=[sms_handler, db, 'evening'],
        id='evening_reminder'
    )

    # Daily summary
    scheduler.add_job(
        send_daily_summary,
        'cron',
        hour=20,
        minute=30,
        args=[sms_handler, db],
        id='daily_summary'
    )

    return scheduler
