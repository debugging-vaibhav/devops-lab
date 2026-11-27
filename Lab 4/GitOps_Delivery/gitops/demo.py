"""Demonstrate initial sync, manual drift, and automatic self-healing."""
from pathlib import Path
import json, subprocess, sys, time
ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
CONTROLLER = [PY, "-m", "gitops.controller", "--once"]

def run_controller():
    return subprocess.run(CONTROLLER, cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()

def read_cluster():
    return json.loads((ROOT / "cluster_state.json").read_text())

def main():
    (ROOT / "evidence" / "reconciliation.log").write_text("")
    # First sync from the committed Git manifest.
    first = run_controller()
    initial = read_cluster()
    # Simulate out-of-band/manual drift, which GitOps should correct.
    drifted = dict(initial)
    drifted["replicas"] = 1
    drifted["image"] = "demo-store:manual-hotfix"
    (ROOT / "cluster_state.json").write_text(json.dumps(drifted, indent=2) + "\n")
    drift_snapshot = read_cluster()
    # Next reconciliation restores the exact desired state from Git.
    repair = run_controller()
    repaired = read_cluster()
    # A subsequent reconciliation sees no difference and makes no changes.
    stable = run_controller()
    report = {
      "initial_reconciliation": first,
      "initial_state": initial,
      "manual_drift": drift_snapshot,
      "reconciliation_after_drift": repair,
      "repaired_state": repaired,
      "second_reconciliation": stable,
      "drift_corrected": repaired == initial,
      "idempotent_when_in_sync": "action=NOOP" in stable,
      "result": "PASS" if repaired == initial and "action=APPLY" in repair and "action=NOOP" in stable else "FAIL"
    }
    (ROOT / "evidence" / "demo_results.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    if report["result"] != "PASS": raise SystemExit(1)

if __name__ == "__main__":
    main()
