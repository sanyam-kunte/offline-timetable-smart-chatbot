from app.intent_classifier import IntentClassifier

classifier = IntentClassifier("models")

questions = [
    "Who teaches Python?",
    "Which subjects does Rahul teach?",
    "Which room is BCA 3rd Semester using?",
    "Which class is in Room 204?",
    "Show the timetable for BCA 3rd Semester.",
    "Who teaches Java?",
]

for question in questions:
    result = classifier.predict(question)

    print("Question :", question)
    print("Result   :", result)
    print("-" * 60)