import re
from rapidfuzz import process, fuzz
from .config import ENTITY_FUZZY_THRESHOLD


class EntityExtractor:

    def __init__(self, aliases):
        self.aliases = aliases
        self.lookup = {}

        for category in (
            "faculty",
            "subject",
            "semester",
            "section",
            "day",
            "room",
            "lab",
        ):
            values = {}

            for canonical, aliases_list in aliases.get(category, {}).items():

                # Canonical value
                values[str(canonical).strip().lower()] = canonical

                # Aliases
                for alias in aliases_list:
                    values[str(alias).strip().lower()] = canonical

            self.lookup[category] = values

    def _exact(self, text, category):
        """
        Find exact aliases.

        Longer/more specific aliases are checked first.
        """

        found = []

        aliases = sorted(
            self.lookup[category],
            key=len,
            reverse=True
        )

        for alias in aliases:

            if not alias:
                continue

            pattern = rf"(?<!\w){re.escape(alias)}(?!\w)"

            if re.search(pattern, text):

                canonical = self.lookup[category][alias]

                if canonical not in found:
                    found.append(canonical)

        return found

    def _fuzzy(self, text, category):

        words = re.findall(
            r"[a-z0-9']+(?:\s+[a-z0-9']+){0,4}",
            text
        )

        choices = list(self.lookup[category])

        candidates = []

        for word in words:

            for match, score, _ in process.extract(
                word,
                choices,
                scorer=fuzz.ratio,
                limit=3
            ):

                if score >= ENTITY_FUZZY_THRESHOLD:

                    candidates.append(
                        (
                            score,
                            self.lookup[category][match]
                        )
                    )

        candidates.sort(
            key=lambda x: x[0],
            reverse=True
        )

        return list(
            dict.fromkeys(
                value for _, value in candidates[:3]
            )
        )

    def _extract_semester(self, text):
        """
        Handles:
        semester 1
        semester 2
        semester 3
        BCA 1
        BCA 2nd semester
        BCA 3rd semester
        """

        patterns = [
            r"\bsemester\s*(1|2|3|4|5|6|7|8)\b",
            r"\bsem\s*(1|2|3|4|5|6|7|8)\b",
            r"\bbca\s*(1|2|3|4|5|6|7|8)\s*(?:st|nd|rd|th)?\s*(?:sem|semester)?\b",
        ]

        for pattern in patterns:

            match = re.search(pattern, text)

            if match:

                number = int(match.group(1))

                ordinal = {
                    1: "1st",
                    2: "2nd",
                    3: "3rd",
                    4: "4th",
                    5: "5th",
                    6: "6th",
                    7: "7th",
                    8: "8th",
                }[number]

                return [f"BCA {ordinal} Semester"]

        return []

    def _extract_section(self, text):

        # Prefer explicit forms:
        # section A
        # division A

        match = re.search(
            r"\b(?:section|division)\s*([a-z])\b",
            text
        )

        if match:
            return [match.group(1).upper()]

        # Only accept standalone A/B when the query
        # is clearly class-related.
        if re.search(
            r"\b(class|semester|sem|batch|division|section)\b",
            text
        ):
            match = re.search(
                r"\b([ab])\b",
                text
            )

            if match:
                return [match.group(1).upper()]

        return []

    def extract(self, text):

        t = text.lower()

        entities = {}

        # -----------------------------------------
        # FACULTY
        # -----------------------------------------

        faculty_exact = self._exact(t, "faculty")

        if faculty_exact:
            entities["faculty"] = faculty_exact[:3]
        else:
            faculty_fuzzy = self._fuzzy(t, "faculty")
            if faculty_fuzzy:
                entities["faculty"] = faculty_fuzzy

        # -----------------------------------------
        # SUBJECT
        # -----------------------------------------

        subject_exact = self._exact(
            t,
            "subject"
        )

        if subject_exact:
            entities["subject"] = subject_exact[:3]
        else:
            subject_fuzzy = self._fuzzy(
                t,
                "subject"
            )

            if subject_fuzzy:
                entities["subject"] = subject_fuzzy

        # -----------------------------------------
        # SEMESTER
        # -----------------------------------------

        semester = self._extract_semester(t)

        if semester:
            entities["semester"] = semester

        # -----------------------------------------
        # SECTION
        # -----------------------------------------

        section = self._extract_section(t)

        if section:
            entities["section"] = section

        # -----------------------------------------
        # DAY
        # -----------------------------------------

        day = self._exact(
            t,
            "day"
        )

        if day:
            entities["day"] = day[:3]

        # -----------------------------------------
        # ROOM
        # -----------------------------------------

        room = self._exact(
            t,
            "room"
        )

        if room:
            entities["room"] = room[:3]

        # -----------------------------------------
        # LAB
        # -----------------------------------------

        lab = self._exact(
            t,
            "lab"
        )

        if lab:
            entities["lab"] = lab[:3]

            # Lab should not simultaneously
            # become a normal room.
            entities.pop("room", None)

        # -----------------------------------------
        # TIME
        # -----------------------------------------

        entities["time"] = []

        tm = re.search(
            r"\b(\d{1,2})(?::(\d{2}))?\s*(am|pm)\b",
            t
        )

        if tm:

            hour = int(tm.group(1))
            minute = int(tm.group(2) or 0)
            period = tm.group(3)

            if period == "pm" and hour != 12:
                hour += 12

            if period == "am" and hour == 12:
                hour = 0

            entities["time"] = [
                f"{hour:02d}:{minute:02d}"
            ]

        # -----------------------------------------
        # Remove empty values
        # -----------------------------------------

        return {
            key: value
            for key, value in entities.items()
            if value
        }