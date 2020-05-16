"""
Check-in Reminder Scheduler
"""

from apscheduler.schedulers.background import BackgroundScheduler
from config import Config

def send_reminders(sms_handler, db, time_of_day='morning'):
    households = db.get_active_households()
    sent = 0
    for household in households:
        if household.get('opted_out'):
            continue
        success = sms_handler.send_reminder(household['phone'], household['name'], time_of_day)
        if success:
            sent += 1
    print(f"  Sent {sent} {time_of_day} reminders")

def setup_scheduler(sms_handler, db):
    scheduler = BackgroundScheduler()
    scheduler.add_job(send_reminders, 'cron', hour=8, minute=0,
                      args=[sms_handler, db, 'morning'], id='morning_reminder')
    scheduler.add_job(send_reminders, 'cron', hour=13, minute=0,
                      args=[sms_handler, db, 'afternoon'], id='afternoon_reminder')
    scheduler.add_job(send_reminders, 'cron', hour=18, minute=0,
                      args=[sms_handler, db, 'evening'], id='evening_reminder')
    return scheduler
