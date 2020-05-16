"""
Check-in Reminder Scheduler
Morning and evening only. Three was too many.
"""

from apscheduler.schedulers.background import BackgroundScheduler
from config import Config

def send_reminders(sms_handler, db, time_of_day='morning'):
    households = db.get_active_households()
    sent = 0
    skipped = 0
    print(f"\n  Sending {time_of_day} reminders to {len(households)} households...")
    for household in households:
        if household.get('opted_out'):
            skipped += 1
            continue
        success = sms_handler.send_reminder(household['phone'], household['name'], time_of_day)
        if success:
            sent += 1
        else:
            skipped += 1
    print(f"  Sent: {sent}, Skipped: {skipped}")

def setup_scheduler(sms_handler, db):
    scheduler = BackgroundScheduler()
    scheduler.add_job(send_reminders, 'cron', hour=Config.MORNING_HOUR, minute=0,
                      args=[sms_handler, db, 'morning'], id='morning_reminder')
    scheduler.add_job(send_reminders, 'cron', hour=Config.EVENING_HOUR, minute=0,
                      args=[sms_handler, db, 'evening'], id='evening_reminder')
    return scheduler
