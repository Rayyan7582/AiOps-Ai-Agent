# 5–10 Minute Demo Video Script (Suggested)

## 0:00–0:30 — Intro
Hi, I’m <Your Name>. This is my AI-focused technical challenge submission: an AI-driven AIOps agent prototype that monitors logs and metrics, detects anomalies, classifies incidents, and recommends or triggers automated remediation actions.

## 0:30–1:30 — Problem
In cloud operations, large volumes of telemetry make manual monitoring difficult. Operators need help detecting anomalies, understanding incident types, and responding quickly.

## 1:30–3:00 — Architecture
Walk through `architecture.png` and `docs/design.md`.
Key pieces:
- telemetry ingest
- anomaly detection with Isolation Forest
- log classification using TF‑IDF + Linear SVM
- agent decision policy that chooses automated actions

## 3:00–6:00 — Live Demo
Run:
- `python main.py --demo`
Show:
- training the log model
- anomaly flags + log classification outputs
- chosen actions and the generated `runs/` artifact

Optionally run:
- `python main.py --monitor --steps 20`

## 6:00–7:30 — AI Concepts
- Isolation Forest: unsupervised anomaly detection for metrics
- TF‑IDF + SVM: supervised NLP classification for log lines
- Agent policy: autonomous decision-making combining signals + confidence

## 7:30–9:00 — Challenges & Lessons
- With small data, it’s important to show explainability and confidence thresholds.
- Balancing false positives vs missed incidents.
- Keeping automation safe by default (simulation mode).

## 9:00–10:00 — Future Work
- Real telemetry integrations (OpenTelemetry/Prometheus)
- Real remediation hooks (K8s, cloud autoscaling)
- Feedback loop / policy learning for better actions over time
