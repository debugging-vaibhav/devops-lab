"""Simulated deployment step. Credentials are passed through environment only."""
import json
from app.service import start

def deploy():
    result = start()
    # Report deployment metadata only; no secret values are serialized.
    print(json.dumps({"deployment": "simulated", "application": "secure-demo", **result}))
    return result

if __name__ == "__main__":
    deploy()
