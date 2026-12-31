from app.intent_classifier import IntentClassifier
# Create a NEW classifier object.
# It should automatically load the existing model.
classifier = IntentClassifier("models")

print("Model loaded successfully.")

question = "What is scheduled in Room 103?"

intent, confidence = classifier.predict(question)

print()
print("Question:", question)
print("Predicted Intent:", intent)
print("Confidence:", round(confidence, 4))