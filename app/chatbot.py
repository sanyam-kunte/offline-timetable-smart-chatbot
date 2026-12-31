import json
import logging
from pathlib import Path

from app.config import DATA_DIR, MODEL_DIR, MAX_RESULTS
from app.normalizer import TextNormalizer
from app.entity_extractor import EntityExtractor
from app.intent_classifier import IntentClassifier
from app.query_engine import (
    search,
    faculty_by_subject,
    subjects_by_faculty,
    faculty_by_class,
    rooms_by_class,
    classes_by_room,
    lab_occupancy,
    room_occupancy,
    subject_by_class,
    faculty_schedule,
    class_schedule,
    room_schedule,
)


logging.basicConfig(
    filename=str(Path(__file__).resolve().parents[1] / "logs" / "chatbot.log"),
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)


class TimetableChatbot:
    def __init__(self):
        aliases = json.loads(
            (DATA_DIR / "aliases.json").read_text(encoding="utf-8")
        )
        self.normalizer = TextNormalizer(aliases)
        self.entities = EntityExtractor(aliases)
        self.classifier = IntentClassifier(MODEL_DIR)

    def _filters(self, entities):
        return {
            k: v[0] if isinstance(v, list) and v else v
            for k, v in entities.items()
            if k in {
                "faculty", "subject", "semester",
                "section", "day", "room", "lab", "time"
            } and v
        }

    def _rule_intent(self, text, entities):
        t = text.lower()
        has = lambda *ws: any(w in t for w in ws)

        # Strong, explainable rules are intentionally used before ML.
        # GENERAL_TIMETTABLE_SEARCH takes precedence when day/time + subject are present
        # e.g., "Who teaches Mathematics on Tuesday?" should be GENERAL_TIMETTABLE_SEARCH
        if entities.get("subject") and (entities.get("day") or entities.get("time")):
            return "GENERAL_TIMETTABLE_SEARCH"

        if entities.get("subject") and entities.get("semester") and not entities.get("day") and not entities.get("time"):
            return "GENERAL_TIMETABLE_SEARCH"

        if entities.get("subject") and has(
            "teach", "teaches", "teaching", "handles",
            "takes", "faculty"
        ):
            if entities.get("faculty") and not has(
                "what subject", "which subject", "subjects"
            ):
                return "GENERAL_TIMETABLE_SEARCH"
            return "FACULTY_BY_SUBJECT"

        if entities.get("faculty") and has(
            "subject", "subjects", "what does", "which papers"
        ):
            return "SUBJECTS_BY_FACULTY"

        if entities.get("semester") and has(
            "who teaches", "which faculty", "faculty for", "teachers"
        ):
            return "FACULTY_BY_CLASS"

        # CLASS_BY_ROOM: when "which class/what class/which batch/semester" + room/lab - check BEFORE ROOM_SCHEDULE
        if (entities.get("room") or entities.get("lab")) and has(
            "which class", "what class", "which batch", "which semester"
        ):
            return "CLASS_BY_ROOM"

        # ROOM_SCHEDULE: "scheduled/hold/show/timetable/schedule" + room/lab
        if (entities.get("room") or entities.get("lab")) and has(
            "scheduled", "hold", "what is scheduled", "show", "schedule", "timetable"
        ):
            return "ROOM_SCHEDULE"

        if entities.get("lab") and has(
            "occup", "using", "in use", "assigned", "booked", "used"
        ):
            return "LAB_OCCUPANCY"

        if entities.get("room") and has(
            "occup", "using", "in use", "assigned", "booked", "used"
        ):
            return "ROOM_OCCUPANCY"

        # "who/using" + room -> ROOM_OCCUPANCY (but CLASS_BY_ROOM already handled above)
        if entities.get("room") and has(
            "who", "occup", "using", "scheduled"
        ):
            return "ROOM_OCCUPANCY"

        if entities.get("semester") and has(
            "which room", "what room", "where"
        ):
            return "ROOM_BY_CLASS"

        # "room for/which room/where" + semester - common user phrasing
        if entities.get("semester") and has("room for", "which room", "where"):
            return "ROOM_BY_CLASS"

        if (entities.get("semester") and entities.get("section") and
            entities.get("subject")):
            return "SUBJECT_BY_CLASS"

        if entities.get("semester") and has(
            "timetable", "schedule", "routine", "show", "weekly"
        ):
            return "CLASS_SCHEDULE"

        if entities.get("faculty") and has(
            "timetable", "schedule", "routine", "show", "weekly"
        ):
            return "FACULTY_SCHEDULE"

        if entities.get("room") and has(
            "timetable", "schedule", "routine", "show", "weekly"
        ):
            return "ROOM_SCHEDULE"

        if entities.get("subject") and entities.get("semester"):
            return "GENERAL_TIMETABLE_SEARCH"

        if entities.get("day") or entities.get("time"):
            return "GENERAL_TIMETABLE_SEARCH"

        return None

    def _answer(self, intent, filters):
        if intent == "FACULTY_BY_SUBJECT":
            rows = faculty_by_subject(filters)
            return (
                "Faculty: " + ", ".join(dict.fromkeys(
                    r["faculty_name"] for r in rows
                ))
            ) if rows else None

        if intent == "SUBJECTS_BY_FACULTY":
            rows = subjects_by_faculty(filters)
            return (
                "Subjects: " + ", ".join(dict.fromkeys(
                    r["subject_name"] for r in rows
                ))
            ) if rows else None

        if intent == "FACULTY_BY_CLASS":
            rows = faculty_by_class(filters)
            return (
                "Faculty: " + ", ".join(dict.fromkeys(
                    r["faculty_name"] for r in rows
                ))
            ) if rows else None

        if intent == "ROOM_BY_CLASS":
            rows = rooms_by_class(filters)
            if not rows:
                return None

            places = []
            for r in rows:
                places.append(
                    r["lab_name"]
                    if r.get("lab_name")
                    else f"Room {r['room']}"
                )

            return "Rooms: " + ", ".join(dict.fromkeys(places))

        if intent == "CLASS_BY_ROOM":
            rows = classes_by_room(filters)
            if not rows:
                return None

            return "Classes: " + ", ".join(
                dict.fromkeys(
                    f"{r['semester']} Section {r['section']}"
                    for r in rows
                )
            )

        if intent == "LAB_OCCUPANCY":
            rows = lab_occupancy(filters)
            if not rows:
                return None

            lines = []
            for r in rows[:MAX_RESULTS]:
                lines.append(
                    f"{r['day']} {r['start_time']}-{r['end_time']} | "
                    f"{r['semester']} Section {r['section']} | "
                    f"{r['subject_name']} | {r['faculty_name']} | Lab: {r['lab_name']}"
                )

            return "\n".join(lines)

        if intent == "ROOM_OCCUPANCY":
            rows = room_occupancy(filters)
            if not rows:
                return None

            lines = []
            for r in rows[:MAX_RESULTS]:
                location = (
                    r["lab_name"]
                    if r.get("lab_name")
                    else f"Room {r['room']}"
                )
                lines.append(
                    f"{r['day']} {r['start_time']}-{r['end_time']} | "
                    f"{r['semester']} Section {r['section']} | "
                    f"{r['subject_name']} | {r['faculty_name']} | {location}"
                )

            return "\n".join(lines)

        if intent == "SUBJECT_BY_CLASS":
            rows = subject_by_class(filters)
            if not rows:
                return None

            lines = []
            for r in rows:
                location = (
                    r["lab_name"]
                    if r.get("lab_name")
                    else f"Room {r['room']}"
                )
                lines.append(
                    f"{r['day']} {r['start_time']}-{r['end_time']} | "
                    f"{r['subject_name']} ({r['subject_code']}) | "
                    f"{r['faculty_name']} | {location}"
                )

            return "Subjects for class:\n" + "\n".join(lines)

        if intent == "FACULTY_SCHEDULE":
            rows = faculty_schedule(filters)
            if not rows:
                return None

            lines = []
            for r in rows:
                location = (
                    r["lab_name"]
                    if r.get("lab_name")
                    else f"Room {r['room']}"
                )
                lines.append(
                    f"{r['day']} {r['start_time']}-{r['end_time']} | "
                    f"{r['semester']} Section {r['section']} | "
                    f"{r['subject_name']} | {location}"
                )

            return f"Schedule for {filters.get('faculty', 'faculty')}:\n" + "\n".join(lines)

        if intent == "CLASS_SCHEDULE":
            rows = class_schedule(filters)
            if not rows:
                return None

            lines = []
            for r in rows:
                location = (
                    r["lab_name"]
                    if r.get("lab_name")
                    else f"Room {r['room']}"
                )
                lines.append(
                    f"{r['day']} {r['start_time']}-{r['end_time']} | "
                    f"{r['subject_name']} | {r['faculty_name']} | {location}"
                )

            sem = filters.get("semester", "")
            sec = filters.get("section", "")
            return f"Schedule for {sem} Section {sec}:\n" + "\n".join(lines)

        if intent == "ROOM_SCHEDULE":
            rows = room_schedule(filters)
            if not rows:
                return None

            lines = []
            for r in rows:
                lines.append(
                    f"{r['day']} {r['start_time']}-{r['end_time']} | "
                    f"{r['semester']} Section {r['section']} | "
                    f"{r['subject_name']} | {r['faculty_name']}"
                )

            return f"Schedule for Room {filters.get('room', 'room')}:\n" + "\n".join(lines)

        rows = search(filters)
        if not rows:
            return None

        lines = []
        for r in rows[:MAX_RESULTS]:
            location = (
                r["lab_name"]
                if r.get("lab_name")
                else f"Room {r['room']}"
            )

            lines.append(
                f"{r['day']} {r['start_time']}-{r['end_time']} | "
                f"{r['semester']} Section {r['section']} | "
                f"{r['subject_name']} | {r['faculty_name']} | {location}"
            )

        return "\n".join(lines)

    def chat(self, text):
        normalized_text = self.normalizer.normalize(text)
        entities = self.entities.extract(normalized_text)
        filters = self._filters(entities)

        intent = self._rule_intent(normalized_text, entities)

        if intent is None:
            intent = self.classifier.predict(normalized_text)

        answer = self._answer(intent, filters)

        if answer:
            logging.info("Intent=%s Filters=%s", intent, filters)
            return answer

        return (
            "Sorry, I couldn't find matching timetable information. "
            "Please try specifying the faculty, subject, semester, "
            "section, day, or room."
        )