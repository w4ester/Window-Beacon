"""
Check-in Reminder Scheduler
"""

from apscheduler.schedulers.background import BackgroundScheduler

def send_reminders(sms_handler, db, time_of_day='morning'):
    households = db.get_active_households()
    for household in households:
        sms_handler.send_reminder(household['phone'], household['name'], time_of_day)

def setup_scheduler(sms_handler, db):
    scheduler = BackgroundScheduler()
    scheduler.add_job(send_reminders, 'cron', hour=8, minute=0,
                      args=[sms_handler, db, 'morning'], id='morning_reminder')
    scheduler.add_job(send_reminders, 'cron', hour=18, minute=0,
                      args=[sms_handler, db, 'evening'], id='evening_reminder')
    return scheduler
