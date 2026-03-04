from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, Optional

@dataclass
class AgentDecision:
    action: str
    reason: str
    severity: str
    details: Dict[str, Any]

class AIOpsAgent:
    """
    A minimal agent policy that merges:
    - metric anomaly signal
    - NLP-based log classification
    - confidence thresholds
    Then chooses an autonomous action.
    """
    def __init__(self,
                 conf_threshold: float = 0.55,
                 anomaly_required_for_remediation: bool = True):
        self.conf_threshold = conf_threshold
        self.anomaly_required_for_remediation = anomaly_required_for_remediation

    def decide(self,
               is_anomaly: bool,
               anomaly_score: float,
               log_label: str,
               log_conf: float,
               point: Dict[str, Any]) -> AgentDecision:

        severity = "low"
        action = "no_action"
        reason = "Telemetry appears normal."

        # Determine severity heuristics
        if is_anomaly:
            severity = "medium"
        if point.get("error_rate", 0) > 5 or point.get("latency_ms", 0) > 400:
            severity = "high"

        confident = log_conf >= self.conf_threshold

        def remediation_allowed() -> bool:
            return (not self.anomaly_required_for_remediation) or is_anomaly

        # Decision policy
        if log_label == "cpu_issue" and confident and remediation_allowed():
            action = "restart_service"
            reason = "High-confidence CPU issue + anomaly detected; restarting affected service."
        elif log_label == "memory_issue" and confident and remediation_allowed():
            action = "scale_up"
            reason = "High-confidence memory issue + anomaly detected; scaling resources."
        elif log_label == "db_issue" and confident:
            action = "open_incident"
            reason = "Database incident detected; opening incident and notifying on-call."
        elif log_label == "network_issue" and confident:
            action = "notify"
            reason = "Network issue detected; notifying on-call."
        elif is_anomaly and not confident:
            action = "notify"
            reason = "Metric anomaly detected but log classification uncertain; notifying for triage."
        else:
            action = "no_action"
            reason = "No strong signals requiring action."

        details = {
            "is_anomaly": is_anomaly,
            "anomaly_score": anomaly_score,
            "log_label": log_label,
            "log_confidence": log_conf,
            "point": point,
            "policy": {
                "conf_threshold": self.conf_threshold,
                "anomaly_required_for_remediation": self.anomaly_required_for_remediation,
            }
        }
        return AgentDecision(action=action, reason=reason, severity=severity, details=details)
