from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple, List
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV

LABELS = ["cpu_issue", "memory_issue", "db_issue", "network_issue", "normal"]

@dataclass
class ClassificationResult:
    label: str
    confidence: float

class LogClassifier:
    """
    Simple NLP classifier:
      TF-IDF -> Linear SVM (with calibration to produce probabilities).
    """
    def __init__(self, random_state: int = 42):
        base_clf = LinearSVC()
        self.pipeline: Pipeline = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1,2), min_df=1)),
            ("clf", CalibratedClassifierCV(base_clf, method="sigmoid", cv=3)),
        ])
        self.fitted = False

    def fit(self, train_df: pd.DataFrame) -> None:
        X = train_df["text"].astype(str).tolist()
        y = train_df["label"].astype(str).tolist()
        self.pipeline.fit(X, y)
        self.fitted = True

    def predict(self, log_line: str) -> ClassificationResult:
        if not self.fitted:
            raise RuntimeError("Log classifier not fitted. Call fit() first.")
        probs = self.pipeline.predict_proba([log_line])[0]
        idx = int(probs.argmax())
        label = self.pipeline.classes_[idx]
        conf = float(probs[idx])
        return ClassificationResult(label=label, confidence=conf)
