# AI-Driven AIOps Agent (Prototype)

A lightweight **AI-driven AIOps agent** that monitors log + metric streams, detects anomalies, classifies incidents, and recommends (or triggers) automated remediation actions.

This is a **prototype** designed for a short technical challenge: it focuses on clear AI concepts, agent decision-making, and autonomy rather than production hardening.

## What it does

- **Ingests** sample operational telemetry:
  - application/system **logs**
  - time-series **metrics** (CPU, memory, latency, error rate)
- **Detects anomalies** in metrics using an ML model (**Isolation Forest**)
- **Classifies incidents** from log lines using NLP (**TF‑IDF + Linear SVM**)
- **Decides actions** with an agent policy (rules + confidence thresholds)
- **Executes automated actions** in a safe, simulated way (prints + writes to `runs/`)

## Architecture

See [`docs/design.md`](docs/design.md) and `architecture.png`.

## AI techniques used

1. **Anomaly Detection (ML):** Isolation Forest on metrics features  
2. **Log Classification (NLP/ML):** TF‑IDF + Linear SVM multi-class classifier  
3. **Autonomous Decision Logic (Agent):** combines anomaly signals + log classifications + confidence to choose actions  
4. **Automation:** remediation executor simulates restart/scale/alert and produces an action report

## Quickstart

### 1) Install

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate

pip install -r requirements.txt
```

### 2) Run a full demo

```bash
python main.py --demo
```

This will:
- train the log classifier on a small dataset
- generate sample telemetry
- detect anomalies, classify logs, and take actions
- output run artifacts under `runs/`

### 3) Run interactive monitoring loop

```bash
python main.py --monitor --steps 30
```

## Repository layout

```
aiops-ai-agent/
  main.py
  src/
    telemetry.py
    anomaly.py
    nlp_classifier.py
    agent.py
    executor.py
    utils.py
  data/
    logs_train.csv
  docs/
    design.md
    video_script.md
  architecture.png
  requirements.txt
```

## Assumptions

- This prototype runs locally with **synthetic telemetry** + a tiny labeled dataset for logs.
- Remediation actions are **simulated** (safe by default). Integrations (K8s, ITSM, Slack, cloud APIs) are left as future work.

## Future improvements

- Online learning + drift detection for evolving log patterns
- Root-cause analysis graph (service dependency graph) + causal inference
- Real integrations: Kubernetes, Prometheus, OpenTelemetry, ServiceNow, Slack/Teams
- Policy learning (contextual bandits / RL) for action optimization with feedback loops
- Add LLM-based summarization for incident reports (guardrailed)

## License
MIT
