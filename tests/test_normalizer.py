import json
from pathlib import Path

from app.normalizer import TextNormalizer


# Find aliases.json
BASE_DIR = Path(__file__).resolve().parent.parent
ALIASES_PATH = BASE_DIR / "data" / "aliases.json"

# Load aliases
with open(ALIASES_PATH, "r", encoding="utf-8") as file:
    aliases = json.load(file)

# Create normalizer
normalizer = TextNormalizer(aliases)


# Test questions
tests = [
    "WHEN IS PYTHON LECTURE?",
    "What is the 3rd semester schedule?",
    "Who tecahes Python?",
    "Which semseter has this subject?",
    "Show the timetble.",
    "Is the lab occuped?",
    "Who is the facutly?",
]


print("=" * 60)
print("TEXT NORMALIZER TEST")
print("=" * 60)

for question in tests:
    result = normalizer.prepare(question)

    print(f"\nInput : {question}")
    print(f"Output: {result}")

print("\n" + "=" * 60)
print("TEST COMPLETED")
print("=" * 60)