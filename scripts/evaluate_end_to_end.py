import csv
import json
from pathlib import Path
from collections import defaultdict

from app.normalizer import TextNormalizer
from app.entity_extractor import EntityExtractor
from app.intent_classifier import IntentClassifier
from app.config import DATA_DIR, MODEL_DIR, CONFIDENCE_THRESHOLD


BASE_DIR = Path(__file__).resolve().parent.parent
INTENTS_PATH = BASE_DIR / "data" / "intents.csv"


def load_evaluation_questions():
    questions = []
    with open(INTENTS_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("question") and row.get("intent"):
                questions.append({
                    "question": row["question"].strip(),
                    "expected_intent": row["intent"].strip()
                })
    return questions


def rule_intent(text, entities):
    t = text.lower()
    has = lambda *ws: any(w in t for w in ws)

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

    if entities.get("semester") and entities.get("section") and entities.get("subject"):
        return "SUBJECT_BY_CLASS"

    if entities.get("semester") and entities.get("section"):
        if has("timetable", "schedule", "routine", "show", "weekly"):
            return "CLASS_SCHEDULE"

    if entities.get("semester") and has(
        "which room", "what room", "where"
    ):
        return "ROOM_BY_CLASS"

    if entities.get("room") and has(
        "who", "occup", "using", "scheduled"
    ):
        return "ROOM_OCCUPANCY"

    if entities.get("room") and has(
        "what is scheduled", "show", "schedule", "timetable"
    ):
        return "ROOM_SCHEDULE"

    if entities.get("lab") and has(
        "occup", "using", "in use", "assigned", "booked", "used"
    ):
        return "LAB_OCCUPANCY"

    if entities.get("day") or entities.get("time"):
        return "GENERAL_TIMETABLE_SEARCH"

    if entities.get("faculty") and has(
        "timetable", "schedule", "routine", "show", "weekly"
    ):
        return "FACULTY_SCHEDULE"

    if entities.get("subject") and entities.get("semester"):
        return "GENERAL_TIMETTABLE_SEARCH"

    if entities.get("room") and has(
        "which class", "what class", "which batch"
    ):
        return "CLASS_BY_ROOM"

    return None


def evaluate_chatbot():
    questions = load_evaluation_questions()
    print(f"Loaded {len(questions)} evaluation questions from data/intents.csv")

    aliases = json.loads((DATA_DIR / "aliases.json").read_text(encoding="utf-8"))
    normalizer = TextNormalizer(aliases)
    entities = EntityExtractor(aliases)
    classifier = IntentClassifier(MODEL_DIR)

    results = {
        "correct": 0,
        "incorrect": 0,
        "no_match": 0,
        "total": len(questions),
        "by_intent": defaultdict(lambda: {"correct": 0, "total": 0}),
        "predictions": [],
    }

    print("=" * 80)
    print("END-TO-END EVALUATION")
    print("=" * 80)
    print(f"{'Question':<50} {'Expected':<20} {'Predicted':<20} {'Status'}")
    print("-" * 80)

    for item in questions:
        question = item["question"]
        expected = item["expected_intent"]

        normalized_text = normalizer.normalize(question)
        entity_result = entities.extract(normalized_text)

        prediction_result = classifier.predict(normalized_text)
        predicted_intent = prediction_result[0] if prediction_result else None

        rule_intent_result = rule_intent(normalized_text, entity_result)

        if rule_intent_result is not None:
            final_intent = str(rule_intent_result)
        else:
            final_intent = str(predicted_intent) if predicted_intent else None

        if final_intent == expected:
            status = "CORRECT"
            results["correct"] += 1
        else:
            status = "INCORRECT"
            results["incorrect"] += 1

            if predicted_intent is None:
                results["no_match"] += 1

        results["by_intent"][expected]["total"] += 1
        if final_intent == expected:
            results["by_intent"][expected]["correct"] += 1

        results["predictions"].append({
            "question": question,
            "expected_intent": expected,
            "predicted_intent": final_intent,
            "rule_intent": rule_intent_result,
            "ml_intent": predicted_intent,
            "status": status
        })

        exp_display = expected[:18] if len(expected) > 18 else expected
        pred_display = str(final_intent)[:18] if final_intent else "None"[:18]
        print(f"{question[:48]:<50} {exp_display:<20} {pred_display:<20} {status}")

    print("-" * 80)
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total questions: {results['total']}")
    print(f"Correct: {results['correct']}")
    print(f"Incorrect: {results['incorrect']}")
    print(f"No match (ML prediction was None): {results['no_match']}")

    if results["total"] > 0:
        accuracy = results["correct"] / results["total"] * 100
        print(f"Accuracy: {accuracy:.2f}%")

    print("\n" + "=" * 80)
    print("PER-INTENT ACCURACY")
    print("=" * 80)
    print(f"{'Intent':<25} {'Correct':<10} {'Total':<10} {'Accuracy':<10}")
    print("-" * 45)

    for intent, stats in sorted(results["by_intent"].items()):
        if stats["total"] > 0:
            intent_acc = stats["correct"] / stats["total"] * 100
            print(f"{intent:<25} {stats['correct']:<10} {stats['total']:<10} {intent_acc:.1f}%")

    # Save detailed results to JSON
    output_path = BASE_DIR / "logs" / "evaluation_results.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"\nDetailed results saved to: {output_path}")

    return results


if __name__ == "__main__":
    evaluate_chatbot()