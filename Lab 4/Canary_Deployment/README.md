# Canary Deployment Practical

**Vaibhav Bhardwaj | Roll No. 2301730192 | B.Tech CSE AI/ML Sec-C | DevOps & Automation Lab**

## Aim
Gradually route a subset of users/requests to a new version, measure rollout health, and automatically roll back when the error-rate threshold is exceeded.

## Architecture
- Stable v1: `127.0.0.1:8001`
- Canary v2: `127.0.0.1:8002`
- Router: stable client endpoint `127.0.0.1:8000`
- `traffic.json`: canary traffic weight (0.0 to 1.0)
- `rollout.py`: changes canary traffic percentage atomically
- `metrics.py`: records request count, failures, error rate, average latency, p95 latency, and version distribution
- `controller.py`: sets canary weight to 0 when error rate exceeds threshold

## Run
Python 3.9+; standard library only.

```bash
python -m canary.demo
python -m unittest discover -s tests -v
```

The demo uses a stable backend with 0% injected failures and a canary backend with 30% injected failures. It stages 1%, 5%, and 10% traffic, measures 300 requests at each stage, then intentionally raises canary exposure to 50% and evaluates 500 requests against a 5% overall error-rate threshold. A breach triggers automatic rollback to 0%.

## Manual operation
Start stable and canary apps, then the proxy (see `evidence` log names or `demo.py` for exact commands). Change the percentage:
```bash
python -m canary.rollout 1
python -m canary.rollout 5
python -m canary.rollout 10
python -m canary.rollout 0
```
Metrics can be sampled from Python:
```python
from canary.metrics import sample
print(sample("http://127.0.0.1:8000/", 300))
```

## Rollout policy
Example policy: progress from 1% to 5% to 10% to 25% to 50% to 100% only if error rate stays at or below 5%, p95 latency stays within the service SLO, and key business metrics do not regress. This educational controller implements the error-rate trigger; latency and business metrics are reported for operator review.

## Advantages
- Limits blast radius by exposing only a small cohort initially.
- Validates behavior under real request paths before full release.
- Metrics-based rollback reduces time spent serving a bad release.
- Allows progressive confidence building.

## Limitations
- Requires reliable traffic routing and representative traffic.
- Small samples can be statistically noisy; use minimum sample windows.
- Session affinity, user segmentation, and regional routing require additional logic.
- This local router is not a production load balancer; it lacks distributed telemetry, request draining, and durable rollout state.
- The injected canary failures are synthetic test conditions, not real production defects.

## Production considerations
Use a service mesh or ingress/load balancer with weighted routing, metrics from Prometheus/OpenTelemetry, dashboards/alerts, automated analysis, rollout controller such as Argo Rollouts/Flagger, and explicit error-rate/latency/business guardrails.
