import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "timetable.db"


def create_database():
    conn = sqlite3.connect(DATABASE_PATH)

    cursor = conn.cursor()

    # Create timetable table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            faculty_name TEXT NOT NULL,
            subject_name TEXT NOT NULL,
            semester INTEGER NOT NULL,
            section TEXT NOT NULL,
            day TEXT NOT NULL,
            room TEXT NOT NULL
        )
    """)

    # Sample timetable data
    timetable_data = [
        ("Faculty A", "Python", 3, "A", "Monday", "101"),
        ("Faculty B", "DBMS", 3, "A", "Monday", "102"),
        ("Faculty C", "Data Structures", 3, "B", "Tuesday", "103"),
        ("Faculty A", "Python", 3, "B", "Wednesday", "101"),
        ("Faculty D", "Mathematics", 3, "A", "Thursday", "104"),
        ("Faculty B", "DBMS", 3, "B", "Friday", "102"),
        ("Faculty C", "Data Structures", 3, "A", "Monday", "103"),
        ("Faculty A", "Python", 4, "A", "Tuesday", "105"),
    ]

    cursor.executemany("""
        INSERT INTO timetable
        (
            faculty_name,
            subject_name,
            semester,
            section,
            day,
            room
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, timetable_data)

    conn.commit()
    conn.close()

    print("Database created successfully!")
    print(f"Database location: {DATABASE_PATH}")


if __name__ == "__main__":
    create_database()