"""
Dashboard Helpers
Generates summary data for the web dashboard.

Neighborhood status, check-in history, participation stats.
"""

from datetime import datetime, timedelta


class DashboardHelper:

    def __init__(self, db):
        self.db = db

    def get_stats(self):
        """Get current neighborhood status."""
        today_stats = self.db.get_today_stats()
        total_households = self.db.count_households()

        if today_stats['total'] > 0:
            participation_pct = int(
                (today_stats['checked_in'] / today_stats['total']) * 100
            )
        else:
            participation_pct = 0

        return {
            'date': today_stats['date'],
            'checked_in': today_stats['checked_in'],
            'total_active': today_stats['total'],
            'total_households': total_households,
            'participation_pct': participation_pct,
        }
