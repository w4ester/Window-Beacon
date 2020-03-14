"""
Dashboard Helpers
"""

class DashboardHelper:
    def __init__(self, db):
        self.db = db

    def get_stats(self):
        total = self.db.count_households()
        active = len(self.db.get_active_households())
        return {'total_households': total, 'total_active': active, 'checked_in': 0, 'participation_pct': 0}
