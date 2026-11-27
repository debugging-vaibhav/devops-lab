"""A minimal GitOps reconciler: Git-tracked desired state is authoritative."""
from pathlib import Path
import json, subprocess, time, argparse

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifests" / "deployment.json"
CLUSTER = ROOT / "cluster_state.json"
AUDIT = ROOT / "evidence" / "reconciliation.log"

def git_revision():
    return subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True
    ).strip()

def reconcile():
    desired = json.loads(MANIFEST.read_text())
    actual = json.loads(CLUSTER.read_text()) if CLUSTER.exists() else {}
    changes = {k: {"from": actual.get(k), "to": v}
               for k, v in desired.items() if actual.get(k) != v}
    if changes:
        CLUSTER.write_text(json.dumps(desired, indent=2) + "\n")
        line = f"revision={git_revision()} action=APPLY changes={json.dumps(changes, sort_keys=True)}"
    else:
        line = f"revision={git_revision()} action=NOOP state=IN_SYNC"
    AUDIT.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT.open("a") as f: f.write(line + "\n")
    print(line)
    return bool(changes)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--interval", type=float, default=2.0)
    args = parser.parse_args()
    if args.once:
        reconcile()
        return
    while True:
        reconcile()
        time.sleep(args.interval)

if __name__ == "__main__":
    main()
