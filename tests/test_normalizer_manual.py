from app.normalizer import TextNormalizer

aliases = {
    "subject": {
        "Python Programming": ["python", "python prog"],
        "Java Programming": ["java", "java prog"]
    }
}

normalizer = TextNormalizer(aliases)

test_questions = [
    "WHO TEACHES PYTHON?",
    "Who tecahes Python?",
    "Show BCA 3rd Semester timetable.",
    "  Who   teaches   Java?  ",
    "Who OCCUPED Lab 2?"
]

for question in test_questions:
    result = normalizer.prepare(question)

    print("Original :", question)
    print("Prepared :", result)
    print("-" * 50)


# python -m tests.test_normalizer_manual