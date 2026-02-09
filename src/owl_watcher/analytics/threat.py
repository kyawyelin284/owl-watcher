from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split


@dataclass
class ThreatModelResult:
    report: Dict[str, object]
    accuracy: float


class ThreatPredictor:
    def __init__(self, *, random_state: int = 42) -> None:
        self.model = RandomForestClassifier(
            n_estimators=200, random_state=random_state, class_weight="balanced"
        )

    def train(self, data: pd.DataFrame, label_column: str = "label") -> ThreatModelResult:
        X = data.drop(columns=[label_column])
        y = data[label_column]
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y if len(y.unique()) > 1 else None
        )
        self.model.fit(X_train, y_train)
        preds = self.model.predict(X_test)
        report = classification_report(y_test, preds, output_dict=True, zero_division=0)
        return ThreatModelResult(report=report, accuracy=report["accuracy"])

    def predict(self, features: pd.DataFrame):
        return self.model.predict(features)

    def save(self, path: str) -> None:
        joblib.dump(self.model, path)

    def load(self, path: str) -> None:
        self.model = joblib.load(path)
