from pathlib import Path
import sys,json,pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,classification_report

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

from app.normalizer import TextNormalizer
from app.intent_classifier import IntentClassifier

df=pd.read_csv(ROOT/"data"/"intents.csv").dropna(subset=["question","intent"])
aliases=json.loads((ROOT/"data"/"aliases.json").read_text(encoding="utf-8"))
norm=TextNormalizer(aliases)

X=[norm.prepare(x) for x in df.question.astype(str)]
y=df.intent.astype(str)

X_train,X_test,y_train,y_test=train_test_split(
    X,y,test_size=0.25,random_state=42,stratify=y)

model=IntentClassifier(ROOT/"models")
model.train(X_train,y_train)
pred=[model.predict(x)[0] for x in X_test]

print("Intent accuracy:",round(accuracy_score(y_test,pred),4))
print(classification_report(y_test,pred,zero_division=0))
print("\nIMPORTANT:This is intent accuracy only,not end-to-end answer accuracy.")