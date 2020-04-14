"""
Database Models
SQLite storage for households and check-ins.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'beacon.db')

class Database:

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute('''
            CREATE TABLE IF NOT EXISTS households (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE,
                active INTEGER DEFAULT 1,
                created TEXT
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS checkins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                household_id INTEGER,
                response TEXT,
                timestamp REAL,
                created TEXT,
                FOREIGN KEY (household_id) REFERENCES households(id)
            )
        ''')
        conn.commit()
        conn.close()

    def add_household(self, name, phone):
        conn = sqlite3.connect(self.db_path)
        conn.execute('INSERT OR IGNORE INTO households (name, phone) VALUES (?, ?)', (name, phone))
        conn.commit()
        conn.close()

    def get_households(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute('SELECT * FROM households ORDER BY name').fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def count_households(self):
        conn = sqlite3.connect(self.db_path)
        count = conn.execute('SELECT COUNT(*) FROM households').fetchone()[0]
        conn.close()
        return count

    def get_household_by_phone(self, phone):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute('SELECT * FROM households WHERE phone = ?', (phone,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def record_checkin(self, household_id, response_text):
        import time
        from datetime import datetime
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            'INSERT INTO checkins (household_id, response, timestamp, created) VALUES (?, ?, ?, ?)',
            (household_id, response_text, time.time(), datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )
        conn.commit()
        conn.close()

    def get_active_households(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute('SELECT * FROM households WHERE active = 1 ORDER BY name').fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_recent_checkins(self, limit=20):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute('''
            SELECT c.*, h.name as household_name
            FROM checkins c JOIN households h ON c.household_id = h.id
            ORDER BY c.timestamp DESC LIMIT ?
        ''', (limit,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def opt_out_household(self, household_id):
        conn = sqlite3.connect(self.db_path)
        conn.execute('UPDATE households SET opted_out = 1 WHERE id = ?', (household_id,))
        conn.commit()
        conn.close()

    def opt_in_household(self, household_id):
        conn = sqlite3.connect(self.db_path)
        conn.execute('UPDATE households SET opted_out = 0 WHERE id = ?', (household_id,))
        conn.commit()
        conn.close()

    def get_today_stats(self):
        from datetime import datetime
        conn = sqlite3.connect(self.db_path)
        today = datetime.now().strftime('%Y-%m-%d')
        total = conn.execute('SELECT COUNT(*) FROM households WHERE active = 1').fetchone()[0]
        checked = conn.execute("SELECT COUNT(DISTINCT household_id) FROM checkins WHERE created LIKE ?", (f"{today}%",)).fetchone()[0]
        conn.close()
        return {'checked_in': checked, 'total': total, 'date': today}
