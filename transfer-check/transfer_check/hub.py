"""The hub: decides what happens to each batch and keeps an append-only audit log."""
import json
import time

from . import config


class Hub:
    def __init__(self, log_path):
        self.log_path = log_path
        self.batches = {}

    def _log(self, event, **fields):
        entry = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": event, **fields}
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")
        return entry

    def submit(self, batch_id, gate1_problems, risk_severity, rows):
        if gate1_problems:
            decision, reason = "held", "file does not match the sheet"
        elif risk_severity in config.HOLD_ON_SEVERITY:
            decision, reason = "held", f"price risk: {risk_severity}"
        else:
            decision, reason = "released", "checks passed"
        notify = bool(gate1_problems) or risk_severity in config.NOTIFY_ON_SEVERITY
        self.batches[batch_id] = {"decision": decision, "rows": rows}
        self._log("submitted", batch=batch_id, decision=decision, reason=reason,
                  risk=risk_severity, gate1_problems=len(gate1_problems), notify_lead=notify)
        return decision, reason, notify

    def lead_decides(self, batch_id, lead, release, note):
        b = self.batches[batch_id]
        if b["decision"] != "held":
            raise ValueError("only a held batch can be released or rejected")
        b["decision"] = "released" if release else "rejected"
        self._log("lead_decision", batch=batch_id, lead=lead, decision=b["decision"], note=note)
        return b["decision"]
