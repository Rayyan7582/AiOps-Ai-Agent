from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List
import os
from .utils import ensure_dir, write_json, now_id

@dataclass
class ExecutionRecord:
    action: str
    severity: str
    reason: str
    details: Dict[str, Any]

class ActionExecutor:
    """
    Safe-by-default executor.
    Actions are simulated and recorded to disk for explainability.
    """
    def __init__(self, base_dir: str = "runs", simulate: bool = True):
        self.base_dir = base_dir
        self.simulate = simulate
        ensure_dir(self.base_dir)
        self.run_id = now_id()
        self.run_dir = os.path.join(self.base_dir, self.run_id)
        ensure_dir(self.run_dir)
        self.records: List[ExecutionRecord] = []

    def execute(self, decision) -> None:
        rec = ExecutionRecord(
            action=decision.action,
            severity=decision.severity,
            reason=decision.reason,
            details=decision.details,
        )
        self.records.append(rec)

        prefix = "[SIM]" if self.simulate else "[EXEC]"
        print(f"{prefix} action={rec.action} severity={rec.severity} reason={rec.reason}")

        # Persist after each action for robustness
        self.flush()

    def flush(self) -> None:
        out = {
            "run_id": self.run_id,
            "simulate": self.simulate,
            "records": [
                {
                    "action": r.action,
                    "severity": r.severity,
                    "reason": r.reason,
                    "details": r.details,
                } for r in self.records
            ],
        }
        write_json(os.path.join(self.run_dir, "actions.json"), out)
