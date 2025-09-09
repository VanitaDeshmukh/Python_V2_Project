
import pymysql
from contextlib import contextmanager
import datetime
from utils.helpers import verify_password



class DatabaseManager:
    def __init__(self, host='localhost', user='root', password='root', db='senior_hygiene_caretaker'):
        self.host = host
        self.user = user
        self.password = password
        self.db = db

    @contextmanager
    def get_connection(self):
        conn = pymysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.db,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False
        )
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def get_user_by_username(self, username):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
                return cursor.fetchone()

    def username_exists(self, username):
        return self.get_user_by_username(username) is not None

    def add_user(self, username, password_hash, role, name, location=None, contact=None, skills=None, age=None):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO users (username, password, role, name, location, contact, skills, age)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (username, password_hash, role, name, location, contact, skills, age))

    def update_user_password(self, username, new_password_hash):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("UPDATE users SET password=%s WHERE username=%s", (new_password_hash, username))

    def validate_user(self, username, password, role):
        user = self.get_user_by_username(username)
        stored_hash = None
        if user and user.get("role", "").lower() == role.lower():
            stored_hash = user.get("password")
        if stored_hash is not None and verify_password(password, stored_hash):
            return user
        return None

    def get_caregivers(self):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT username, name, location, contact, skills FROM users WHERE role='Caregiver'")
                return cursor.fetchall()

    def add_allocation(self, caretaker, caregiver, duration, status, joining_date, ending_date):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO allocations (caretaker, caregiver, duration, status, joining_date, ending_date)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (caretaker, caregiver, duration, status, joining_date, ending_date))

    def get_allocations_for_caretaker(self, caretaker_username):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM allocations WHERE caretaker=%s ORDER BY joining_date DESC",
                    (caretaker_username,)
                )
                return cursor.fetchall()

    def get_tasks_for_caretaker(self, caretaker_username):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT at.*
                    FROM assigned_tasks at
                    JOIN allocations a ON at.caregiver = a.caregiver
                    WHERE a.caretaker = %s
                    ORDER BY at.created_at DESC
                """, (caretaker_username,))
                return cursor.fetchall()

    def add_task(self, caretaker, caregiver, task, skill, time):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO assigned_tasks (caretaker, caregiver, task, skill, time, status, reason, created_at)
                    VALUES (%s, %s, %s, %s, %s, 'Pending', '', %s)
                """, (caretaker, caregiver, task, skill, time, datetime.datetime.now()))

    def get_chat_messages(self, user1, user2):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT * FROM chat
                    WHERE (from_user=%s AND to_user=%s) OR (from_user=%s AND to_user=%s)
                    ORDER BY timestamp ASC
                """, (user1, user2, user2, user1))
                return cursor.fetchall()

    def add_chat_message(self, from_user, to_user, message):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO chat (from_user, to_user, message, timestamp) 
                    VALUES (%s, %s, %s, %s)
                """, (from_user, to_user, message, datetime.datetime.now()))

    def add_user(self, username, password_hash, role, name, location=None, contact=None, skills=None, age=None):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO users (username, password, role, name, location, contact, skills, age)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (username, password_hash, role, name, location, contact, skills, age))

    def get_assignments_for_caregiver(self, caregiver_username):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM allocations WHERE caregiver=%s AND status='Active' ORDER BY joining_date DESC",
                    (caregiver_username,)
                )
                return cursor.fetchall()

    def get_tasks_for_caregiver(self, caregiver_username):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM assigned_tasks WHERE caregiver=%s ORDER BY created_at DESC",
                    (caregiver_username,)
                )
                return cursor.fetchall()

    def update_task_status(self, task_id, status, reason=None):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "UPDATE assigned_tasks SET status=%s, reason=%s WHERE id=%s",
                    (status, reason or "", task_id)
                )



    # Payments operations
    def add_payment(self, caretaker, caregiver, caregiver_name, skills, start_date, end_date, total_days, daily_fee, total_fee):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO caregiver_payments
                    (caretaker, caregiver, caregiver_name, skills, start_date, end_date, total_days, daily_fee, total_fee, timestamp)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (caretaker, caregiver, caregiver_name, skills, start_date, end_date, total_days, daily_fee, total_fee, datetime.datetime.now()))

    def get_payments_for_caregiver(self, caregiver_username):
        with self.get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT * FROM caregiver_payments WHERE caregiver=%s ORDER BY timestamp DESC", (caregiver_username,))
                return cursor.fetchall()


# Global instance to use across app
db = DatabaseManager()


