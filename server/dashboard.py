"""
Dashboard Helpers
"""

from datetime import datetime

class DashboardHelper:
    def __init__(self, db):
        self.db = db

    def get_stats(self):
        today_stats = self.db.get_today_stats()
        total = self.db.count_households()
        if today_stats['total'] > 0:
            pct = int((today_stats['checked_in'] / today_stats['total']) * 100)
        else:
            pct = 0
        return {
            'date': today_stats['date'],
            'checked_in': today_stats['checked_in'],
            'total_active': today_stats['total'],
            'total_households': total,
            'participation_pct': pct,
        }
