from __future__ import annotations
import random
from dataclasses import dataclass
from typing import List, Dict, Tuple
import numpy as np
import pandas as pd

@dataclass
class TelemetryPoint:
    t: int
    cpu: float
    memory: float
    latency_ms: float
    error_rate: float
    log_line: str

LOG_TEMPLATES = {
    "cpu_issue": [
        "WARNING: CPU usage above 90% for service api-gateway",
        "WARNING: CPU saturation detected on node worker-3",
        "ERROR: Request queue growing due to high CPU utilization",
    ],
    "memory_issue": [
        "WARNING: Memory usage above 85% for service payments",
        "ERROR: OutOfMemoryError in service recommender",
        "WARNING: Memory pressure detected; potential leak suspected",
    ],
    "db_issue": [
        "ERROR: Database connection timeout to primary",
        "ERROR: Deadlock detected in database transactions",
        "WARNING: DB query latency high; connection pool exhausted",
    ],
    "network_issue": [
        "ERROR: Network packet loss detected between services",
        "WARNING: DNS resolution failure for dependency service",
        "ERROR: TLS handshake timeout to upstream endpoint",
    ],
    "normal": [
        "INFO: Service started successfully",
        "INFO: Health check passed",
        "INFO: Processed request successfully",
    ],
}

def generate_metrics(n: int = 200, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    # baseline "normal"
    cpu = rng.normal(45, 8, n).clip(0, 100)
    memory = rng.normal(55, 10, n).clip(0, 100)
    latency = rng.normal(120, 25, n).clip(20, 800)
    error_rate = rng.normal(0.8, 0.5, n).clip(0, 20)

    df = pd.DataFrame({
        "t": np.arange(n),
        "cpu": cpu,
        "memory": memory,
        "latency_ms": latency,
        "error_rate": error_rate,
    })

    # inject a few incidents (spikes)
    for _ in range(max(3, n // 60)):
        i = int(rng.integers(10, n-10))
        kind = rng.choice(["cpu", "memory", "latency", "error"])
        if kind == "cpu":
            df.loc[i:i+2, "cpu"] = rng.normal(95, 2, 3).clip(0, 100)
        elif kind == "memory":
            df.loc[i:i+3, "memory"] = rng.normal(92, 3, 4).clip(0, 100)
        elif kind == "latency":
            df.loc[i:i+2, "latency_ms"] = rng.normal(650, 60, 3).clip(20, 1200)
        else:
            df.loc[i:i+3, "error_rate"] = rng.normal(8, 2, 4).clip(0, 30)

    # add simple derivatives (helps anomaly model)
    df["cpu_delta"] = df["cpu"].diff().fillna(0)
    df["mem_delta"] = df["memory"].diff().fillna(0)
    df["lat_delta"] = df["latency_ms"].diff().fillna(0)
    df["err_delta"] = df["error_rate"].diff().fillna(0)

    return df

def generate_logs_for_metrics(df: pd.DataFrame, seed: int = 123) -> List[str]:
    rng = np.random.default_rng(seed)
    logs = []

    for _, row in df.iterrows():
        # map high metric states to likely log categories (noisy on purpose)
        probs = {
            "cpu_issue": 0.05 + (row["cpu"] > 85) * 0.40,
            "memory_issue": 0.05 + (row["memory"] > 85) * 0.35,
            "db_issue": 0.04 + (row["latency_ms"] > 400) * 0.20 + (row["error_rate"] > 5) * 0.15,
            "network_issue": 0.04 + (row["latency_ms"] > 400) * 0.15,
            "normal": 0.82,
        }
        # normalize
        keys = list(probs.keys())
        p = np.array([probs[k] for k in keys], dtype=float)
        p = p / p.sum()
        cls = rng.choice(keys, p=p)
        template = rng.choice(LOG_TEMPLATES[cls])
        logs.append(template)

    return logs
