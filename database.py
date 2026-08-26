import sqlite3
import os
import pandas as pd
from datetime import datetime, timedelta

class DatabaseManager:
    def __init__(self, db_path):
        self.db_path = db_path
        self.csv_path = os.path.join(os.path.dirname(db_path), "PartsBender_Master.csv")
        self._initialize_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _initialize_db(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL)''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS preset_tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE NOT NULL)''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS task_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_name TEXT NOT NULL,
                    project_name TEXT NOT NULL,
                    duration_hours REAL NOT NULL,
                    task_description TEXT,
                    log_date DATE DEFAULT (DATE('now')),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('''CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)''')
            cursor.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('compliance_threshold', '7.5')")
            
            cursor.execute("SELECT COUNT(*) FROM users")
            if cursor.fetchone()[0] == 0:
                for name in ["Alex", "Jordan", "Sam"]:
                    cursor.execute("INSERT OR IGNORE INTO users (name) VALUES (?)", (name,))
            
            # Pre-load Mission Type Presets
            cursor.execute("SELECT COUNT(*) FROM preset_tasks")
            if cursor.fetchone()[0] == 0:
                presets = [
                    "General Project / Tasks", "Annual Leave", "No Task",
                    "Project Alpha", "Project Beta",
                    "Project Gamma", "Project Delta",
                    "Maintenance", "Research & Development"
                ]
                for p in presets:
                    cursor.execute("INSERT OR IGNORE INTO preset_tasks (name) VALUES (?)", (p,))
            
            conn.commit()

    # --- SYNC METHODS ---
    def import_from_csv(self, custom_path=None):
        path = custom_path if custom_path else self.csv_path
        if not os.path.exists(path):
            return False
        try:
            df = pd.read_csv(path)
            required_cols = ['USER', 'PROJECT', 'HOURS', 'TASK', 'DATE']
            if all(col in df.columns for col in required_cols):
                with self._get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM task_logs")
                    for _, row in df.iterrows():
                        cursor.execute('''
                            INSERT INTO task_logs (user_name, project_name, duration_hours, task_description, log_date)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (row['USER'], row['PROJECT'], row['HOURS'], row['TASK'], row['DATE']))
                    conn.commit()
                return True
        except Exception as e:
            print(f"Import Error: {e}")
        return False

    def export_to_csv(self, custom_path=None):
        path = custom_path if custom_path else self.csv_path
        try:
            logs = self.get_all_entries()
            df = pd.DataFrame(logs, columns=["ID", "DATE", "USER", "PROJECT", "TASK", "HOURS"])
            df_export = df[["USER", "PROJECT", "HOURS", "TASK", "DATE"]]
            df_export.to_csv(path, index=False)
            return True
        except Exception as e:
            print(f"Export Error: {e}")
        return False

    # --- DATA METHODS ---
    def get_all_entries(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, log_date, user_name, project_name, task_description, duration_hours
                FROM task_logs
                ORDER BY log_date DESC, created_at DESC
            ''')
            return cursor.fetchall()

    def add_entry(self, date, user, project, task, hours):
        if not user or not user.strip():
            raise ValueError("User name cannot be empty.")
        if not project or not project.strip():
            raise ValueError("Project name cannot be empty.")
        try:
            hours_val = float(hours)
            if hours_val <= 0:
                raise ValueError("Duration hours must be greater than zero.")
        except (ValueError, TypeError):
            raise ValueError("Duration hours must be a valid positive number.")
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format.")

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO task_logs (log_date, user_name, project_name, task_description, duration_hours)
                VALUES (?, ?, ?, ?, ?)
            ''', (date, user.strip(), project.strip(), task, hours_val))
            conn.commit()

    def delete_entry(self, entry_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM task_logs WHERE id = ?", (entry_id,))
            conn.commit()

    def get_all_time_stats(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT project_name, SUM(duration_hours)
                FROM task_logs
                GROUP BY project_name
                ORDER BY SUM(duration_hours) DESC
            ''')
            return cursor.fetchall()

    def get_previous_week_stats(self):
        # Calculate the start and end of the previous week (Monday to Sunday)
        today = datetime.now().date()
        start_of_this_week = today - timedelta(days=today.weekday())
        start_of_prev_week = start_of_this_week - timedelta(days=7)
        end_of_prev_week = start_of_this_week - timedelta(days=1)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT project_name, SUM(duration_hours)
                FROM task_logs
                WHERE log_date BETWEEN ? AND ?
                GROUP BY project_name
                ORDER BY SUM(duration_hours) DESC
            ''', (start_of_prev_week.strftime('%Y-%m-%d'), end_of_prev_week.strftime('%Y-%m-%d')))
            return cursor.fetchall()

    def get_this_week_stats(self, week_offset=0):
        # Calculate the start and end of the week (Monday to Sunday)
        today = datetime.now().date()
        start_of_this_week = today - timedelta(days=today.weekday())
        target_week_start = start_of_this_week + timedelta(weeks=week_offset)
        target_week_end = target_week_start + timedelta(days=6)
        
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT project_name, SUM(duration_hours)
                FROM task_logs
                WHERE log_date BETWEEN ? AND ?
                GROUP BY project_name
                ORDER BY SUM(duration_hours) DESC
            ''', (target_week_start.strftime('%Y-%m-%d'), target_week_end.strftime('%Y-%m-%d')))
            return cursor.fetchall()

    def get_available_weeks(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT strftime('%Y-W%W', log_date) as week_str
                FROM task_logs
                ORDER BY week_str DESC
                LIMIT 12
            ''')
            return [row[0] for row in cursor.fetchall()]

    def get_daily_totals_for_user(self, user_name, year, month):
        target_month = f"{year:04d}-{month:02d}"
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT log_date, SUM(duration_hours) as daily_total
                FROM task_logs
                WHERE user_name = ? AND strftime('%Y-%m', log_date) = ?
                GROUP BY log_date
            ''', (user_name, target_month))
            return {row[0]: row[1] for row in cursor.fetchall()}

    def get_daily_logs_for_user(self, user_name, date_str):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT project_name, task_description, duration_hours
                FROM task_logs
                WHERE user_name = ? AND log_date = ?
                ORDER BY created_at ASC
            ''', (user_name, date_str))
            return cursor.fetchall()

    # --- USER & PRESET TASK MANAGEMENT ---
    def get_users(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM users ORDER BY name ASC")
            return [row[0] for row in cursor.fetchall()]

    def add_user(self, name):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO users (name) VALUES (?)", (name,))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def delete_user(self, name):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE name = ?", (name,))
            conn.commit()

    def get_preset_tasks(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM preset_tasks ORDER BY name ASC")
            return [row[0] for row in cursor.fetchall()]

    def add_preset_task(self, name):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO preset_tasks (name) VALUES (?)", (name,))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def delete_preset_task(self, name):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM preset_tasks WHERE name = ?", (name,))
            conn.commit()

    # --- SETTINGS METHODS ---
    def get_setting(self, key, default=None):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row[0] if row else default

    def save_setting(self, key, value):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
            conn.commit()
