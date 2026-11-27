# Blue-Green Deployment Practical

**Vaibhav Bhardwaj | Roll No. 2301730192 | B.Tech CSE AI/ML Sec-C | DevOps & Automation Lab**

## Aim
Implement a Blue-Green deployment strategy and demonstrate traffic switching between two application environments through a stable endpoint.

## Architecture
- Blue v1.0: `127.0.0.1:8001` (current release)
- Green v2.0: `127.0.0.1:8002` (candidate release)
- Stable proxy: `127.0.0.1:8000`, reads `routing.json` on every request
- `deploy.py`: health-checks the target, then writes a complete new routing file and atomically replaces it; the proxy is never restarted

## Run
Python 3.9+; standard library only.

```bash
python -m blue_green.demo
python -m unittest discover -s tests -v
```

The demo starts Blue and Green, waits for both `/health` endpoints, starts the proxy, sends requests from 12 concurrent workers and switches Blue -> Green -> Blue -> Green -> Blue -> Green while traffic continues. It records environments observed, failed requests and the final active release.

## Manual operation
```bash
python -m blue_green.deploy green
python -m blue_green.deploy blue
curl http://127.0.0.1:8000/health
```

## Limitations
- Two environments double the infrastructure cost.
- Database changes must be compatible with both versions.
- A file-based local proxy is a teaching demonstration, not a production load balancer; it has no connection draining or automated rollback thresholds.
