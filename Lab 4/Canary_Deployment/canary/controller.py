"""Simple metric-based rollout decision: promote or rollback on error-rate threshold."""
from canary.metrics import sample
from canary.rollout import set_weight
import json, argparse

def evaluate(url, count, threshold):
    result=sample(url,count)
    rollback=result["error_rate_percent"] > threshold
    decision="ROLLBACK" if rollback else "CONTINUE"
    if rollback: set_weight(0)
    return {"metrics":result,"threshold_error_rate_percent":threshold,"decision":decision}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--url",default="http://127.0.0.1:8000/")
    p.add_argument("--requests",type=int,default=200)
    p.add_argument("--threshold",type=float,default=5.0)
    a=p.parse_args()
    result=evaluate(a.url,a.requests,a.threshold)
    print(json.dumps(result,indent=2))
if __name__=="__main__": main()
