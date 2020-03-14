"""
Dashboard Helpers
"""

class DashboardHelper:
    def __init__(self, db):
        self.db = db

    def get_stats(self):
        total = self.db.count_households()
        return {'total_households': total, 'checked_in': 0, 'participation_pct': 0}
