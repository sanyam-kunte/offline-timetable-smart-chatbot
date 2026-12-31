import sqlite3
from contextlib import contextmanager
from .config import DATABASE_PATH

@contextmanager
def get_connection():
    """Create a SQLite database connection and automatically close it after use."""
    conn=sqlite3.connect(DATABASE_PATH)
    conn.row_factory=sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def query(sql:str,params=()):
    """Execute a SQL query and return the results as a list of dictionaries."""
    with get_connection() as conn:
        rows=conn.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

def count_rows():
    """Return the total number of records in the timetable table."""
    with get_connection() as conn:
        return conn.execute("SELECT COUNT(*) FROM timetable").fetchone()[0]


def get_subject_count(subject_name: str):
    """Return the number of timetable records for a particular subject."""
    sql="""SELECT COUNT(*)
            FROM timetable
            WHERE subject_name=?"""
    with get_connection() as conn:
        return conn.execute(sql,(subject_name,)).fetchone()[0]