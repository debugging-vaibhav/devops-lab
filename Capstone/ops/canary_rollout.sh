#!/usr/bin/env bash
# Progressive Canary rollout controller for CloudLedger (stable v1.0.0 vs canary v1.1.0).
# Phase 1: 10% canary -> Phase 2: 50% canary -> Phase 3: fault injected at 30% -> SLO gate -> auto-rollback.
set -euo pipefail
NS="capstone-vaibhav"
SLO_ERROR_RATE="5.0"
REQS="${REQS:-40}"
STABLE_PORT=18081
CANARY_PORT=18082

kubectl port-forward -n "${NS}" svc/cloudledger-stable "${STABLE_PORT}:80" >/dev/null 2>&1 &
PF1=$!
kubectl port-forward -n "${NS}" svc/cloudledger-canary "${CANARY_PORT}:80" >/dev/null 2>&1 &
PF2=$!
trap 'kill ${PF1} ${PF2} 2>/dev/null || true' EXIT

restart_canary_forward() {
  kill "${PF2}" 2>/dev/null || true
  sleep 1
  kubectl port-forward -n "${NS}" svc/cloudledger-canary "${CANARY_PORT}:80" >/dev/null 2>&1 &
  PF2=$!
  sleep 3
}
sleep 3

# Weighted traffic split: send REQS requests, routing each to canary with probability WEIGHT.
run_phase() {
  local label="$1" weight="$2"
  python3 - "$label" "$weight" "$REQS" "$STABLE_PORT" "$CANARY_PORT" <<'PY'
import random, sys, urllib.request, urllib.error
label, weight, n, sp, cp = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]
random.seed(42 + int(weight * 100))
hits = {"stable": 0, "canary": 0}; ok = err = 0
for _ in range(n):
    track = "canary" if random.random() < weight else "stable"
    hits[track] += 1
    port = cp if track == "canary" else sp
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/transactions", timeout=3) as r:
            ok += 1 if r.status < 500 else 0
            err += 1 if r.status >= 500 else 0
    except urllib.error.HTTPError as e:
        err += 1 if e.code >= 500 else 0
        ok += 1 if e.code < 500 else 0
    except Exception:
        err += 1
rate = round(err / n * 100, 1)
print(f"[{label}] total={n} stable_hits={hits['stable']} canary_hits={hits['canary']} ok={ok} errors={err} error_rate={rate}%")
open("/tmp/cloudledger_canary_rate", "w").write(str(rate))
PY
}

gate() {
  local rate; rate=$(cat /tmp/cloudledger_canary_rate)
  python3 -c "import sys; sys.exit(0 if float('${rate}') <= float('${SLO_ERROR_RATE}') else 1)"
}

run_phase "PHASE1-10PCT" 0.10
gate && echo ">>> GATE_1 PASSED (error_rate <= ${SLO_ERROR_RATE}%) -> PROMOTE to 50% canary"
run_phase "PHASE2-50PCT" 0.50
gate && echo ">>> GATE_2 PASSED (error_rate <= ${SLO_ERROR_RATE}%) -> Canary v1.1.0 healthy"

echo ""
echo ">>> Injecting fault (FAULT_RATE=0.6) into canary deployment to test SLO rollback gate..."
kubectl set env deploy/cloudledger-canary -n "${NS}" FAULT_RATE=0.6 >/dev/null
kubectl rollout status deploy/cloudledger-canary -n "${NS}" --timeout=90s >/dev/null
restart_canary_forward
run_phase "PHASE3-FAULTY" 0.30
if ! gate; then
  RATE=$(cat /tmp/cloudledger_canary_rate)
  echo ">>> ROLLBACK_TRIGGERED error_rate=${RATE}% > ${SLO_ERROR_RATE}% SLO threshold -> scaling canary=0 & routing 100% to stable v1.0.0"
  kubectl scale deploy/cloudledger-canary -n "${NS}" --replicas=0 >/dev/null
  kubectl set env deploy/cloudledger-canary -n "${NS}" FAULT_RATE=0.0 >/dev/null
  REQS=20 run_phase "POST-ROLLBACK" 0.0
  echo ">>> CANARY_ROLLBACK_RECOVERED 100% traffic on stable v1.0.0 with $(cat /tmp/cloudledger_canary_rate)% errors"
else
  echo ">>> Canary within SLO -> PROMOTE"
fi
