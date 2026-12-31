from .database import query


# =========================================================
# General Search
# =========================================================

def search(filters=None):
    """
    General timetable search.

    Supported filters:
        faculty
        subject
        semester
        section
        day
        room
        lab
        time
    """

    filters = filters or {}

    sql = """
        SELECT *
        FROM timetable
        WHERE 1 = 1
    """

    params = []

    # -----------------------------------------------------
    # Faculty
    # -----------------------------------------------------

    faculty = filters.get("faculty")

    if faculty:
        if isinstance(faculty, list):
            faculty = faculty[0]

        sql += """
            AND faculty_name = ?
        """

        params.append(faculty)

    # -----------------------------------------------------
    # Subject
    # -----------------------------------------------------

    subject = filters.get("subject")

    if subject:
        if isinstance(subject, list):
            subject = subject[0]

        sql += """
            AND subject_name = ?
        """

        params.append(subject)

    # -----------------------------------------------------
    # Semester
    # -----------------------------------------------------

    semester = filters.get("semester")

    if semester:
        if isinstance(semester, list):
            semester = semester[0]

        # Handle numeric semester
        if isinstance(semester, int):
            sql += """
                AND semester = ?
            """
            params.append(semester)

        else:
            # Extract number from strings such as
            # "3rd", "Semester 3", etc.
            import re

            match = re.search(
                r"(\d+)",
                str(semester)
            )

            if match:
                sem_num = int(match.group(1))
                ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}[sem_num]
                semester_text = f"BCA {ordinal} Semester"
                sql += """
                    AND semester = ?
                """
                params.append(
                    semester_text
                )

    # -----------------------------------------------------
    # Section
    # -----------------------------------------------------

    section = filters.get("section")

    if section:
        if isinstance(section, list):
            section = section[0]

        sql += """
            AND section = ?
        """

        params.append(section)

    # -----------------------------------------------------
    # Day
    # -----------------------------------------------------

    day = filters.get("day")

    if day:
        if isinstance(day, list):
            day = day[0]

        sql += """
            AND LOWER(day) = LOWER(?)
        """

        params.append(day)

    # -----------------------------------------------------
    # Room
    # -----------------------------------------------------

    room = filters.get("room")

    if room:
        if isinstance(room, list):
            room = room[0]

        sql += """
            AND room = ?
        """

        params.append(room)

    # -----------------------------------------------------
    # Lab
    # -----------------------------------------------------

    lab = filters.get("lab")

    if lab:
        if isinstance(lab, list):
            lab = lab[0]

        sql += """
            AND room = ?
        """
        params.append(lab)

    # -----------------------------------------------------
    # Time
    # -----------------------------------------------------

    time = filters.get("time")

    if time:
        if isinstance(time, list):
            time = time[0]

        sql += """
            AND start_time = ?
        """
        params.append(time)

    # -----------------------------------------------------
    # Execute
    # -----------------------------------------------------

    sql += """
        ORDER BY
            semester,
            section,
            day
    """

    return query(
        sql,
        tuple(params)
    )


# =========================================================
# Faculty by Subject
# =========================================================

def faculty_by_subject(filters):
    """
    Find which faculty members teach a subject.
    """

    subject = filters.get("subject")

    if not subject:
        return []

    if isinstance(subject, list):
        subject = subject[0]

    sql = """
        SELECT DISTINCT
            faculty_name,
            subject_name,
            semester,
            section,
            day,
            room
        FROM timetable
        WHERE subject_name = ?
        ORDER BY semester, section, day
    """

    return query(
        sql,
        (subject,)
    )


# =========================================================
# Subjects by Faculty
# =========================================================

def subjects_by_faculty(filters):
    """
    Find subjects taught by a faculty member.
    """

    faculty = filters.get("faculty")

    if not faculty:
        return []

    if isinstance(faculty, list):
        faculty = faculty[0]

    sql = """
        SELECT DISTINCT
            faculty_name,
            subject_name,
            semester,
            section,
            day,
            room
        FROM timetable
        WHERE faculty_name = ?
        ORDER BY subject_name
    """

    return query(
        sql,
        (faculty,)
    )


# =========================================================
# Faculty by Class
# =========================================================

def faculty_by_class(filters):
    """
    Find faculty teaching a particular class.
    """

    semester = filters.get("semester")
    section = filters.get("section")

    if isinstance(semester, list):
        semester = semester[0]

    if isinstance(section, list):
        section = section[0]

    # Normalize semester format if it's a string like "1st" or "semester 1"
    import re
    if semester:
        if isinstance(semester, list):
            semester = semester[0]
        match = re.search(r"(\d+)", str(semester))
        if match:
            sem_num = int(match.group(1))
            # Convert to database format: "BCA 1st Semester"
            ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}[sem_num]
            semester = f"BCA {ordinal} Semester"

    if not semester or not section:
        return []

    sql = """
        SELECT DISTINCT
            faculty_name,
            subject_name,
            semester,
            section,
            day,
            room
        FROM timetable
        WHERE semester = ?
          AND section = ?
        ORDER BY day
    """

    return query(
        sql,
        (
            semester,
            section
        )
    )


# =========================================================
# Rooms by Class
# =========================================================

def rooms_by_class(filters):
    """
    Find rooms used by a particular class.
    """

    semester = filters.get("semester")
    section = filters.get("section")

    if isinstance(semester, list):
        semester = semester[0]

    if isinstance(section, list):
        section = section[0]

    # Normalize semester format if it's a string like "1st" or "semester 1"
    import re
    if semester:
        if isinstance(semester, list):
            semester = semester[0]
        match = re.search(r"(\d+)", str(semester))
        if match:
            sem_num = int(match.group(1))
            # Convert to database format: "BCA 1st Semester"
            ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}[sem_num]
            semester = f"BCA {ordinal} Semester"

    if not semester:
        return []

    if section:
        sql = """
            SELECT DISTINCT
                room,
                subject_name,
                faculty_name,
                semester,
                section,
                day
            FROM timetable
            WHERE semester = ?
              AND section = ?
            ORDER BY day
        """
        return query(sql, (semester, section))

    # No section provided - return all rooms for the semester across all sections
    sql = """
        SELECT DISTINCT
            room,
            subject_name,
            faculty_name,
            semester,
            section,
            day
        FROM timetable
        WHERE semester = ?
        ORDER BY day
    """
    return query(sql, (semester,))


# =========================================================
# Classes by Room
# =========================================================

def classes_by_room(filters):
    """
    Find which classes are using a room.
    """

    room = filters.get("room")

    if not room:
        return []

    if isinstance(room, list):
        room = room[0]

    sql = """
        SELECT
            room,
            subject_name,
            faculty_name,
            semester,
            section,
            day
        FROM timetable
        WHERE room = ?
        ORDER BY semester, section, day
    """

    return query(
        sql,
        (room,)
    )


# =========================================================
# Lab Occupancy
# =========================================================

def lab_occupancy(filters):
    """
    Find lab occupancy - which labs are in use when.
    """

    lab = filters.get("lab")
    day = filters.get("day")
    time = filters.get("time")
    semester = filters.get("semester")
    section = filters.get("section")

    sql = """
        SELECT DISTINCT
            lab_name,
            room,
            subject_name,
            faculty_name,
            semester,
            section,
            day,
            start_time,
            end_time
        FROM timetable
        WHERE lab_name IS NOT NULL
          AND lab_name != ''
    """

    params = []

    if lab:
        if isinstance(lab, list):
            lab = lab[0]
        sql += " AND lab_name = ?"
        params.append(lab)

    if day:
        if isinstance(day, list):
            day = day[0]
        sql += " AND LOWER(day) = LOWER(?)"
        params.append(day)

    if time:
        if isinstance(time, list):
            time = time[0]
        sql += " AND start_time = ?"
        params.append(time)

    if semester:
        if isinstance(semester, list):
            semester = semester[0]
        import re
        match = re.search(r"(\d+)", str(semester))
        if match:
            sem_num = int(match.group(1))
            ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}[sem_num]
            semester_text = f"BCA {ordinal} Semester"
            sql += " AND semester = ?"
            params.append(semester_text)

    if section:
        if isinstance(section, list):
            section = section[0]
        sql += " AND section = ?"
        params.append(section)

    sql += " ORDER BY day, start_time, lab_name"

    return query(sql, tuple(params))


# =========================================================
# Room Occupancy
# =========================================================

def room_occupancy(filters):
    """
    Find room occupancy - which rooms are in use when.
    """

    room = filters.get("room")
    day = filters.get("day")
    time = filters.get("time")
    semester = filters.get("semester")
    section = filters.get("section")

    sql = """
        SELECT DISTINCT
            room,
            room_type,
            lab_name,
            subject_name,
            faculty_name,
            semester,
            section,
            day,
            start_time,
            end_time
        FROM timetable
        WHERE room IS NOT NULL
          AND room != ''
    """

    params = []

    if room:
        if isinstance(room, list):
            room = room[0]
        sql += " AND room = ?"
        params.append(room)

    if day:
        if isinstance(day, list):
            day = day[0]
        sql += " AND LOWER(day) = LOWER(?)"
        params.append(day)

    if time:
        if isinstance(time, list):
            time = time[0]
        sql += " AND start_time = ?"
        params.append(time)

    if semester:
        if isinstance(semester, list):
            semester = semester[0]
        import re
        match = re.search(r"(\d+)", str(semester))
        if match:
            sem_num = int(match.group(1))
            ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}[sem_num]
            semester_text = f"BCA {ordinal} Semester"
            sql += " AND semester = ?"
            params.append(semester_text)

    if section:
        if isinstance(section, list):
            section = section[0]
        sql += " AND section = ?"
        params.append(section)

    sql += " ORDER BY day, start_time, room"

    return query(sql, tuple(params))


# =========================================================
# Subjects by Class
# =========================================================

def subject_by_class(filters):
    """
    Find subjects taught in a particular class (semester + section).
    """

    semester = filters.get("semester")
    section = filters.get("section")

    if isinstance(semester, list):
        semester = semester[0]

    if isinstance(section, list):
        section = section[0]

    import re
    if semester:
        match = re.search(r"(\d+)", str(semester))
        if match:
            sem_num = int(match.group(1))
            ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}[sem_num]
            semester = f"BCA {ordinal} Semester"

    if not semester or not section:
        return []

    sql = """
        SELECT DISTINCT
            subject_name,
            subject_code,
            faculty_name,
            day,
            start_time,
            end_time,
            room,
            lab_name
        FROM timetable
        WHERE semester = ?
          AND section = ?
        ORDER BY day, start_time
    """

    return query(sql, (semester, section))


# =========================================================
# Faculty Schedule
# =========================================================

def faculty_schedule(filters):
    """
    Get full weekly schedule for a faculty member.
    """

    faculty = filters.get("faculty")

    if not faculty:
        return []

    if isinstance(faculty, list):
        faculty = faculty[0]

    sql = """
        SELECT
            day,
            start_time,
            end_time,
            semester,
            section,
            subject_name,
            subject_code,
            room,
            lab_name,
            room_type
        FROM timetable
        WHERE faculty_name = ?
        ORDER BY
            CASE day
                WHEN 'Monday' THEN 1
                WHEN 'Tuesday' THEN 2
                WHEN 'Wednesday' THEN 3
                WHEN 'Thursday' THEN 4
                WHEN 'Friday' THEN 5
                WHEN 'Saturday' THEN 6
                ELSE 7
            END,
            start_time
    """

    return query(sql, (faculty,))


# =========================================================
# Class Schedule
# =========================================================

def class_schedule(filters):
    """
    Get full weekly schedule for a class (semester + section).
    """

    semester = filters.get("semester")
    section = filters.get("section")

    if isinstance(semester, list):
        semester = semester[0]

    if isinstance(section, list):
        section = section[0]

    import re
    if semester:
        match = re.search(r"(\d+)", str(semester))
        if match:
            sem_num = int(match.group(1))
            ordinal = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th", 5: "5th", 6: "6th", 7: "7th", 8: "8th"}[sem_num]
            semester = f"BCA {ordinal} Semester"

    if not semester or not section:
        return []

    sql = """
        SELECT
            day,
            start_time,
            end_time,
            subject_name,
            subject_code,
            faculty_name,
            room,
            lab_name,
            room_type
        FROM timetable
        WHERE semester = ?
          AND section = ?
        ORDER BY
            CASE day
                WHEN 'Monday' THEN 1
                WHEN 'Tuesday' THEN 2
                WHEN 'Wednesday' THEN 3
                WHEN 'Thursday' THEN 4
                WHEN 'Friday' THEN 5
                WHEN 'Saturday' THEN 6
                ELSE 7
            END,
            start_time
    """

    return query(sql, (semester, section))


# =========================================================
# Room Schedule
# =========================================================

def room_schedule(filters):
    """
    Get full weekly schedule for a room.
    """

    room = filters.get("room")

    if not room:
        return []

    if isinstance(room, list):
        room = room[0]

    sql = """
        SELECT
            day,
            start_time,
            end_time,
            semester,
            section,
            subject_name,
            subject_code,
            faculty_name,
            lab_name,
            room_type
        FROM timetable
        WHERE room = ?
        ORDER BY
            CASE day
                WHEN 'Monday' THEN 1
                WHEN 'Tuesday' THEN 2
                WHEN 'Wednesday' THEN 3
                WHEN 'Thursday' THEN 4
                WHEN 'Friday' THEN 5
                WHEN 'Saturday' THEN 6
                ELSE 7
            END,
            start_time
    """

    return query(sql, (room,))