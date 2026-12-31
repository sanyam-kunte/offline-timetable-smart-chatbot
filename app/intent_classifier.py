import pickle
from pathlib import Path
from pyexpat import features
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion
from sklearn.metrics import accuracy_score, classification_report

class IntentClassifier:
    def __init__(self, model_dir):
        self.model_dir = Path(model_dir)
        self.model_path = self.model_dir / "intent_model.pkl"
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.pipeline = None
        if self.model_path.exists():
            self.load()

    def train(self, questions, labels):
        word=TfidfVectorizer(analyzer="word",ngram_range=(1,2),min_df=1,sublinear_tf=True)
        char=TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),min_df=1,sublinear_tf=True)

        features=FeatureUnion([("word",word),("char",char)])
        self.pipeline={"features":features,
                       "classifier":LogisticRegression(max_iter=2500,C=4.0)}
        
        X=features.fit_transform(questions)
        self.pipeline["classifier"].fit(X, labels)
        self.save()

    def predict(self, text):
        X=self.pipeline["features"].transform([text])
        clf=self.pipeline["classifier"]
        probs=clf.predict_proba(X)[0]
        i=probs.argmax()
        return clf.classes_[i],float(probs[i])

    def save(self):
        with open(self.model_path,"wb") as f:
            pickle.dump(self.pipeline, f)

    def load(self):
        with open(self.model_path, "rb") as f:
            self.pipeline=pickle.load(f)