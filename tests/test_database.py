from app.database import query, count_rows, get_subject_count


# 1. First 5 records
print("\n--- First 5 Records ---")

results = query("""
    SELECT *
    FROM timetable
    LIMIT 5
""")

for row in results:
    print(row)


# 2. Find records for a subject
print("\n--- Python Timetable ---")

results = query("""
    SELECT *
    FROM timetable
    WHERE subject_name = ?
""", ("Python",))

for row in results:
    print(row)


# 3. Find records for a faculty
print("\n--- Faculty Records ---")

results = query("""
    SELECT *
    FROM timetable
    WHERE faculty_name = ?
""", ("Faculty A",))

for row in results:
    print(row)


# 4. Count all records
print("\n--- Total Records ---")

print(count_rows())


# 5. Count records for a subject
print("\n--- Python Subject Count ---")

print(get_subject_count("Python"))