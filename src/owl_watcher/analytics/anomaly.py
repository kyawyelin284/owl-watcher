from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.ensemble import IsolationForest


@dataclass
class AnomalyResult:
    scores: np.ndarray
    labels: np.ndarray


class AnomalyDetector:
    def __init__(
        self,
        *,
        method: str = "isolation_forest",
        contamination: float = 0.02,
        dbscan_eps: float = 0.5,
        dbscan_min_samples: int = 5,
        random_state: int = 42,
    ) -> None:
        self.method = method
        self.contamination = contamination
        self.dbscan_eps = dbscan_eps
        self.dbscan_min_samples = dbscan_min_samples
        self.random_state = random_state
        self.model = self._build_model()

    def _build_model(self):
        if self.method == "dbscan":
            return DBSCAN(eps=self.dbscan_eps, min_samples=self.dbscan_min_samples)
        return IsolationForest(
            contamination=self.contamination,
            random_state=self.random_state,
            n_estimators=200,
        )

    def fit(self, features: pd.DataFrame) -> "AnomalyDetector":
        self.model.fit(features)
        return self

    def predict(self, features: pd.DataFrame) -> AnomalyResult:
        if self.method == "dbscan":
            labels = self.model.fit_predict(features)
            scores = np.where(labels == -1, 1.0, 0.0)
            return AnomalyResult(scores=scores, labels=labels)

        scores = -self.model.score_samples(features)
        labels = self.model.predict(features)
        return AnomalyResult(scores=scores, labels=labels)

    def save(self, path: str) -> None:
        joblib.dump(self.model, path)

    def load(self, path: str) -> None:
        self.model = joblib.load(path)
