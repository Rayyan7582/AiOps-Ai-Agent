# Design / Architecture

## Goal

Build a simple AI-driven AIOps agent that demonstrates:
- AI/ML applied to operational telemetry (logs + metrics)
- agent-based decision making
- automation / autonomous behaviors
- explainability via structured run artifacts

## Components

### 1) Telemetry Generator / Ingest (`src/telemetry.py`)
- Produces synthetic time-series metrics (CPU, memory, latency, error_rate)
- Produces log lines representing typical incidents (CPU, DB, memory, network, normal)
- In a real system, this would be replaced by OpenTelemetry/Prometheus + log shipping.

### 2) Anomaly Detector (`src/anomaly.py`)
- Uses **Isolation Forest** to flag outliers in metrics.
- Features: cpu, memory, latency, error_rate (+ simple rolling deltas)
- Outputs: anomaly score, boolean `is_anomaly`.

### 3) Log Classifier (`src/nlp_classifier.py`)
- Uses **TF‑IDF** vectorization + **Linear SVM** classifier.
- Trains on a small labeled dataset at `data/logs_train.csv`.
- Outputs: predicted class + confidence.

Classes:
- `cpu_issue`
- `memory_issue`
- `db_issue`
- `network_issue`
- `normal`

### 4) AIOps Agent Policy (`src/agent.py`)
- Combines:
  - anomaly signals from metrics
  - log class + confidence
  - basic severity heuristics
- Chooses an action:
  - `restart_service` (simulated)
  - `scale_up` (simulated)
  - `open_incident` (simulated)
  - `notify` (simulated)
  - `no_action`

Decision rules (example):
- If anomaly + cpu_issue with high confidence => restart_service
- If memory_issue with anomaly => scale_up
- If db_issue => notify + open_incident
- If network_issue => notify
- Else => no_action

### 5) Executor (`src/executor.py`)
- Executes actions in **simulation mode**:
  - prints what would happen
  - writes JSON report to `runs/<timestamp>/actions.json`
- Future: actual automation hooks (K8s restart, cloud scaling, ticket creation, paging)

## Data flow

1. Generate/ingest telemetry
2. Detect metric anomalies
3. Classify logs
4. Agent decides and executes actions
5. Persist run artifacts for explainability

## Notes on “AI-ness”
- Anomaly detection: ML model learns “normal” ranges without hard-coded thresholds.
- Log classification: NLP model generalizes beyond exact string matching.
- Agent: decision-making logic demonstrates autonomy + operational reasoning.
