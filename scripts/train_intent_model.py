from pathlib import Path
import sys
import pandas as pd
import json

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.normalizer import TextNormalizer
from app.intent_classifier import IntentClassifier

df=pd.read_csv(ROOT/"data"/"intents.csv").dropna(subset=["question","intent"])
aliases=json.loads((ROOT/"data"/"aliases.json").read_text(encoding="utf-8"))
normalizer=TextNormalizer(aliases)

questions=[normalizer.normalize(x)
    for x in df["question"].astype(str)]
labels=df["intent"].astype(str).tolist()

model = IntentClassifier(ROOT / "models")
model.train(questions, labels)

print(f"Trained intent model on {len(df)} examples.")
print("Intents:",sorted(set(labels)))
print("Model:",ROOT/"models"/"intent_model.pkl")