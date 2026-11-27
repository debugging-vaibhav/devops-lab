"""Switch live traffic between Blue and Green after a health check, using an atomic file replace."""
from pathlib import Path
from urllib.request import urlopen
import json, os, tempfile, argparse

ROOT=Path(__file__).resolve().parent.parent
CONFIG=ROOT/"routing.json"
ENVIRONMENTS=("blue","green")

def healthy(url):
    try:
        with urlopen(url+"/health",timeout=1) as r:
            return r.status==200
    except Exception:
        return False

def switch(target, check_health=True):
    if target not in ENVIRONMENTS: raise ValueError("target must be blue or green")
    cfg=json.loads(CONFIG.read_text())
    # Never send traffic to an environment that fails its health check.
    if check_health and not healthy(cfg["upstreams"][target]):
        raise RuntimeError(f"{target} failed health check; traffic not switched")
    previous=cfg["active"]; cfg["active"]=target
    # Write the complete new config to a temp file, then replace in one step.
    fd,tmp=tempfile.mkstemp(dir=ROOT,prefix="routing-",suffix=".json")
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(cfg,f); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,CONFIG)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    print(f"Traffic switched: {previous} -> {target}")
    return previous

def main():
    p=argparse.ArgumentParser()
    p.add_argument("target",choices=ENVIRONMENTS)
    a=p.parse_args(); switch(a.target)
if __name__=="__main__": main()
