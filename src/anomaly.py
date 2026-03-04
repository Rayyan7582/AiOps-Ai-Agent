from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple
import pandas as pd
from sklearn.ensemble import IsolationForest

FEATURES = ["cpu", "memory", "latency_ms", "error_rate", "cpu_delta", "mem_delta", "lat_delta", "err_delta"]

@dataclass
class AnomalyResult:
    score: float
    is_anomaly: bool

class MetricAnomalyDetector:
    """
    Unsupervised anomaly detection using Isolation Forest.
    Learns a profile of 'normal' telemetry and flags outliers.
    """
    def __init__(self, contamination: float = 0.06, random_state: int = 42):
        self.model = IsolationForest(
            n_estimators=200,
            contamination=contamination,
            random_state=random_state,
        )
        self.fitted = False

    def fit(self, metrics_df: pd.DataFrame) -> None:
        X = metrics_df[FEATURES].values
        self.model.fit(X)
        self.fitted = True

    def predict(self, point_row: pd.Series) -> AnomalyResult:
        if not self.fitted:
            raise RuntimeError("Anomaly detector not fitted. Call fit() first.")
        x = point_row[FEATURES].values.reshape(1, -1)
        # IsolationForest: lower scores are more anomalous; predict returns -1 for anomaly
        pred = int(self.model.predict(x)[0])
        score = float(self.model.decision_function(x)[0])
        return AnomalyResult(score=score, is_anomaly=(pred == -1))
