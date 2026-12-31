#!/usr/bin/env python3
"""Initialize the SQLite database from timetable.csv."""

import csv
import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DB_PATH = DATA_DIR / "timetable.db"
CSV_PATH = DATA_DIR / "timetable.csv"

# Schema matching the CSV columns
SCHEMA = """
CREATE TABLE IF NOT EXISTS timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT NOT NULL,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    semester TEXT NOT NULL,
    course TEXT NOT NULL,
    section TEXT NOT NULL,
    subject_code TEXT NOT NULL,
    subject_name TEXT NOT NULL,
    faculty_id TEXT NOT NULL,
    faculty_name TEXT NOT NULL,
    room TEXT NOT NULL,
    room_type TEXT NOT NULL,
    building TEXT NOT NULL,
    lab_name TEXT
);
"""

# Indexes for common query patterns
INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_faculty ON timetable(faculty_name);",
    "CREATE INDEX IF NOT EXISTS idx_subject ON timetable(subject_name);",
    "CREATE INDEX IF NOT EXISTS idx_semester ON timetable(semester);",
    "CREATE INDEX IF NOT EXISTS idx_section ON timetable(section);",
    "CREATE INDEX IF NOT EXISTS idx_day ON timetable(day);",
    "CREATE INDEX IF NOT EXISTS idx_room ON timetable(room);",
    "CREATE INDEX IF NOT EXISTS idx_semester_section ON timetable(semester, section);",
    "CREATE INDEX IF NOT EXISTS idx_faculty_semester ON timetable(faculty_name, semester);",
    "CREATE INDEX IF NOT EXISTS idx_subject_semester ON timetable(subject_name, semester);",
]


def main():
    print(f"Reading CSV from: {CSV_PATH}")
    print(f"Writing database to: {DB_PATH}")

    # Read CSV
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print(f"Read {len(rows)} rows from CSV")

    # Create database
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Drop table if exists (for clean re-runs)
    cursor.execute("DROP TABLE IF EXISTS timetable;")

    # Create table
    cursor.execute(SCHEMA)

    # Create indexes
    for idx_sql in INDEXES:
        cursor.execute(idx_sql)

    # Insert data
    insert_sql = """
        INSERT INTO timetable (
            day, start_time, end_time, semester, course, section,
            subject_code, subject_name, faculty_id, faculty_name,
            room, room_type, building, lab_name
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    for row in rows:
        cursor.execute(insert_sql, (
            row["day"],
            row["start_time"],
            row["end_time"],
            row["semester"],
            row["course"],
            row["section"],
            row["subject_code"],
            row["subject_name"],
            row["faculty_id"],
            row["faculty_name"],
            row["room"],
            row["room_type"],
            row["building"],
            row["lab_name"] if row["lab_name"] else None,
        ))

    conn.commit()

    # Verify
    count = cursor.execute("SELECT COUNT(*) FROM timetable").fetchone()[0]
    print(f"Inserted {count} rows into database")

    # Show sample
    sample = cursor.execute("SELECT * FROM timetable LIMIT 3").fetchall()
    print("\nSample rows:")
    for row in sample:
        print(row)

    conn.close()
    print("\nDatabase initialization complete!")


if __name__ == "__main__":
    main()