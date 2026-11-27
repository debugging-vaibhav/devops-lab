"""Configure canary traffic percentage; 0 means rollback, 100 means full rollout."""
from pathlib import Path
import json, os, tempfile, argparse

ROOT=Path(__file__).resolve().parent.parent
CONFIG=ROOT/"traffic.json"
def set_weight(weight):
    if not 0 <= weight <= 100: raise ValueError("weight must be between 0 and 100")
    cfg=json.loads(CONFIG.read_text())
    cfg["canary_weight"]=weight/100.0
    fd,tmp=tempfile.mkstemp(dir=ROOT,prefix="traffic-",suffix=".json")
    try:
        with os.fdopen(fd,"w") as f:
            json.dump(cfg,f); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,CONFIG)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    print(f"Canary traffic set to {weight}%")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("weight",type=int)
    a=p.parse_args(); set_weight(a.weight)
if __name__=="__main__": main()
