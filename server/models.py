"""
Database Models
SQLite storage for households, check-ins, and beacon status.

No ORM. No framework. Just SQL and dicts.
Same approach that worked for SensorChat-Empathy --
simple, reliable, runs everywhere.
"""

import sqlite3
import time
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'beacon.db')


class Database:

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Create tables if they do not exist."""
        conn = sqlite3.connect(self.db_path)

        conn.execute('''
            CREATE TABLE IF NOT EXISTS households (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE,
                beacon_id TEXT,
                active INTEGER DEFAULT 1,
                opted_out INTEGER DEFAULT 0,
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

        conn.execute('''
            CREATE TABLE IF NOT EXISTS sms_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone TEXT,
                incoming TEXT,
                outgoing TEXT,
                category TEXT,
                timestamp REAL,
                created TEXT
            )
        ''')

        conn.commit()
        conn.close()

    def _dict_from_row(self, cursor, row):
        """Convert a sqlite3 row to a dictionary."""
        return {col[0]: row[idx] for idx, col in enumerate(cursor.description)}

    def _get_conn(self):
        """Get a connection with row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = self._dict_from_row
        return conn

    # --------------------------------------------------------
    # Households
    # --------------------------------------------------------

    def add_household(self, name, phone, beacon_id=None):
        """Add a new household."""
        conn = sqlite3.connect(self.db_path)
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn.execute(
            'INSERT OR IGNORE INTO households (name, phone, beacon_id, created) VALUES (?, ?, ?, ?)',
            (name, phone, beacon_id, now)
        )
        conn.commit()
        conn.close()

    def remove_household(self, household_id):
        """Remove a household by ID."""
        conn = sqlite3.connect(self.db_path)
        conn.execute('DELETE FROM households WHERE id = ?', (household_id,))
        conn.commit()
        conn.close()

    def get_households(self):
        """Get all households."""
        conn = self._get_conn()
        rows = conn.execute('SELECT * FROM households ORDER BY name').fetchall()
        conn.close()
        return rows

    def get_active_households(self):
        """Get households that are active and not opted out."""
        conn = self._get_conn()
        rows = conn.execute(
            'SELECT * FROM households WHERE active = 1 AND opted_out = 0 ORDER BY name'
        ).fetchall()
        conn.close()
        return rows

    def get_household_by_phone(self, phone):
        """Look up a household by phone number."""
        conn = self._get_conn()
        row = conn.execute(
            'SELECT * FROM households WHERE phone = ?', (phone,)
        ).fetchone()
        conn.close()
        return row

    def count_households(self):
        """Count total households."""
        conn = sqlite3.connect(self.db_path)
        count = conn.execute('SELECT COUNT(*) FROM households').fetchone()[0]
        conn.close()
        return count

    def opt_out_household(self, household_id):
        """Mark a household as opted out."""
        conn = sqlite3.connect(self.db_path)
        conn.execute('UPDATE households SET opted_out = 1 WHERE id = ?', (household_id,))
        conn.commit()
        conn.close()

    def opt_in_household(self, household_id):
        """Mark a household as opted back in."""
        conn = sqlite3.connect(self.db_path)
        conn.execute('UPDATE households SET opted_out = 0 WHERE id = ?', (household_id,))
        conn.commit()
        conn.close()

    # --------------------------------------------------------
    # Check-ins
    # --------------------------------------------------------

    def record_checkin(self, household_id, response_text):
        """Record a check-in from a household."""
        conn = sqlite3.connect(self.db_path)
        now_ts = time.time()
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn.execute(
            'INSERT INTO checkins (household_id, response, timestamp, created) VALUES (?, ?, ?, ?)',
            (household_id, response_text, now_ts, now_str)
        )
        conn.commit()
        conn.close()

    def get_recent_checkins(self, limit=20):
        """Get recent check-ins with household names."""
        conn = self._get_conn()
        rows = conn.execute('''
            SELECT c.*, h.name as household_name
            FROM checkins c
            JOIN households h ON c.household_id = h.id
            ORDER BY c.timestamp DESC
            LIMIT ?
        ''', (limit,)).fetchall()
        conn.close()
        return rows

    def get_today_stats(self):
        """Get check-in stats for today."""
        conn = sqlite3.connect(self.db_path)
        today = datetime.now().strftime('%Y-%m-%d')

        total = conn.execute(
            'SELECT COUNT(*) FROM households WHERE active = 1 AND opted_out = 0'
        ).fetchone()[0]

        checked_in = conn.execute('''
            SELECT COUNT(DISTINCT household_id) FROM checkins
            WHERE created LIKE ?
        ''', (f"{today}%",)).fetchone()[0]

        conn.close()
        return {'checked_in': checked_in, 'total': total, 'date': today}

    # --------------------------------------------------------
    # SMS Log
    # --------------------------------------------------------

    def log_sms(self, phone, incoming, outgoing, category):
        """Log an SMS exchange."""
        conn = sqlite3.connect(self.db_path)
        now_ts = time.time()
        now_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn.execute(
            'INSERT INTO sms_log (phone, incoming, outgoing, category, timestamp, created) VALUES (?, ?, ?, ?, ?, ?)',
            (phone, incoming, outgoing, category, now_ts, now_str)
        )
        conn.commit()
        conn.close()

    def get_sms_log(self, limit=50):
        """Get recent SMS log entries."""
        conn = self._get_conn()
        rows = conn.execute(
            'SELECT * FROM sms_log ORDER BY timestamp DESC LIMIT ?',
            (limit,)
        ).fetchall()
        conn.close()
        return rows
