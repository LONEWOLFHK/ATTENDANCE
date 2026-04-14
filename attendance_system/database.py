"""Database setup and connection management."""

import sqlite3
from datetime import datetime
from contextlib import contextmanager

DATABASE_NAME = "attendance.db"


def get_connection():
    """Create a new database connection."""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db_cursor():
    """Context manager for database operations with automatic commit/rollback."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        yield cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


def init_database():
    """Initialize database tables."""
    with get_db_cursor() as cursor:
        # Students table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_number TEXT UNIQUE NOT NULL,
                class TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Attendance table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date DATE NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('PRESENT', 'ABSENT', 'LATE', 'LEAVE')),
                marked_by TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(id),
                UNIQUE(student_id, date)
            )
        """)

        # Create indexes for better query performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_attendance_date
            ON attendance(date)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_attendance_student
            ON attendance(student_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_students_roll
            ON students(roll_number)
        """)

        print("Database initialized successfully!")


def execute_query(query, params=None, fetch=False, fetchall=False):
    """Execute a query with optional parameters."""
    with get_db_cursor() as cursor:
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)

        if fetchall:
            return cursor.fetchall()
        elif fetch:
            return cursor.fetchone()
    return None


def get_table_structure(table_name):
    """Display table schema."""
    with get_db_cursor() as cursor:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        print(f"\n{table_name.upper()} TABLE STRUCTURE:")
        print("-" * 50)
        for col in columns:
            print(f"  {col[1]:15} {col[2]:10}")