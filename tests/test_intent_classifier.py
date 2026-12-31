from app.intent_classifier import IntentClassifier


classifier = IntentClassifier("models")

questions = [
    "What is the schedule for Room 202?",
    "Who teaches BCA 1st Semester?",
    "Show me the timetable for BCA 3rd Semester.",
    "What subjects does Pooja Singh teach?"
]

for question in questions:
    intent, confidence = classifier.predict(question)

    print()
    print("Question:", question)
    print("Predicted Intent:", intent)
    print("Confidence:", round(confidence, 4))