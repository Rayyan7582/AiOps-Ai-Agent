from __future__ import annotations
import argparse
import os
import pandas as pd

from src.telemetry import generate_metrics, generate_logs_for_metrics
from src.anomaly import MetricAnomalyDetector
from src.nlp_classifier import LogClassifier
from src.agent import AIOpsAgent
from src.executor import ActionExecutor

def load_training_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    if not {"text", "label"}.issubset(df.columns):
        raise ValueError("Training data must contain columns: text,label")
    return df

def demo():
    print("=== AIOps AI Agent Demo ===")
    train_path = os.path.join("data", "logs_train.csv")
    train_df = load_training_data(train_path)

    print(f"Training log classifier on {len(train_df)} samples...")
    clf = LogClassifier()
    clf.fit(train_df)

    print("Generating synthetic telemetry...")
    metrics_df = generate_metrics(n=200, seed=42)
    logs = generate_logs_for_metrics(metrics_df, seed=123)
    metrics_df["log_line"] = logs

    print("Fitting anomaly detector...")
    ad = MetricAnomalyDetector(contamination=0.06)
    ad.fit(metrics_df)

    agent = AIOpsAgent(conf_threshold=0.55, anomaly_required_for_remediation=True)
    executor = ActionExecutor(simulate=True)

    # Walk through stream
    print("Running agent over telemetry stream...\n")
    for _, row in metrics_df.iterrows():
        ares = ad.predict(row)
        cres = clf.predict(row["log_line"])

        point = {
            "t": int(row["t"]),
            "cpu": float(row["cpu"]),
            "memory": float(row["memory"]),
            "latency_ms": float(row["latency_ms"]),
            "error_rate": float(row["error_rate"]),
        }

        decision = agent.decide(
            is_anomaly=ares.is_anomaly,
            anomaly_score=ares.score,
            log_label=cres.label,
            log_conf=cres.confidence,
            point=point
        )

        # Only execute if something to do
        if decision.action != "no_action":
            print(f"\n[t={point['t']}] log='{row['log_line']}'")
            print(f"  anomaly={ares.is_anomaly} score={ares.score:.4f}")
            print(f"  log_class={cres.label} conf={cres.confidence:.2f}")
            executor.execute(decision)

    print("\nDone.")
    print(f"Run artifacts saved under: runs/{executor.run_id}/actions.json")

def monitor(steps: int = 30):
    print("=== AIOps AI Agent Monitor (Streaming-ish) ===")
    train_df = load_training_data(os.path.join("data", "logs_train.csv"))
    clf = LogClassifier()
    clf.fit(train_df)

    metrics_df = generate_metrics(n=max(steps, 60), seed=7)
    logs = generate_logs_for_metrics(metrics_df, seed=9)
    metrics_df["log_line"] = logs

    ad = MetricAnomalyDetector(contamination=0.08)
    ad.fit(metrics_df)

    agent = AIOpsAgent(conf_threshold=0.55, anomaly_required_for_remediation=True)
    executor = ActionExecutor(simulate=True)

    for i, row in metrics_df.head(steps).iterrows():
        ares = ad.predict(row)
        cres = clf.predict(row["log_line"])

        point = {
            "t": int(row["t"]),
            "cpu": float(row["cpu"]),
            "memory": float(row["memory"]),
            "latency_ms": float(row["latency_ms"]),
            "error_rate": float(row["error_rate"]),
        }

        decision = agent.decide(ares.is_anomaly, ares.score, cres.label, cres.confidence, point)

        print(f"[t={point['t']:03d}] cpu={point['cpu']:.1f} mem={point['memory']:.1f} "
              f"lat={point['latency_ms']:.0f} err={point['error_rate']:.1f} "
              f"| log={cres.label}({cres.confidence:.2f}) anomaly={ares.is_anomaly}")

        if decision.action != "no_action":
            executor.execute(decision)

    print(f"\nRun artifacts saved under: runs/{executor.run_id}/actions.json")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="Run end-to-end demo")
    ap.add_argument("--monitor", action="store_true", help="Run streaming-like monitor loop")
    ap.add_argument("--steps", type=int, default=30, help="Steps for monitor mode")
    args = ap.parse_args()

    if args.demo:
        demo()
    elif args.monitor:
        monitor(args.steps)
    else:
        print("Nothing to do. Try: python main.py --demo")

if __name__ == "__main__":
    main()
