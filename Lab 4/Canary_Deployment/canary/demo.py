"""Demonstrate staged rollout and automatic rollback when canary error rate breaches threshold."""
from pathlib import Path
import subprocess,sys,time,json,os
from urllib.request import urlopen
ROOT=Path(__file__).resolve().parent.parent
PY=sys.executable
procs=[]
def start(args,name):
    log=open(ROOT/"evidence"/name,"w")
    p=subprocess.Popen([PY,*args],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    procs.append((p,log))
def ready(url):
    end=time.time()+8
    while time.time()<end:
        try:
            with urlopen(url,timeout=.4) as r:
                if r.status==200:return
        except Exception: time.sleep(.06)
    raise RuntimeError("Service did not become ready: "+url)
def run(*args):
    return subprocess.run([PY,*args],cwd=ROOT,check=True,capture_output=True,text=True)
def main():
    try:
        start(["-m","canary.app","--version","stable-v1","--port","8001","--fail-rate","0"],"stable.log")
        # Canary has deliberate 30% failures so rollback can be demonstrated deterministically at rollout scale.
        start(["-m","canary.app","--version","canary-v2","--port","8002","--fail-rate","0.30"],"canary.log")
        ready("http://127.0.0.1:8001/health"); ready("http://127.0.0.1:8002/health")
        (ROOT/"traffic.json").write_text(json.dumps({"stable":"http://127.0.0.1:8001","canary":"http://127.0.0.1:8002","canary_weight":0.0}))
        start(["-m","canary.proxy","--port","8000","--config","traffic.json"],"proxy.log")
        ready("http://127.0.0.1:8000/health")
        stages=[]
        for weight in [1,5,10]:
            run("-m","canary.rollout",str(weight))
            from canary.metrics import sample
            m=sample("http://127.0.0.1:8000/",300)
            stages.append({"canary_weight_percent":weight,"metrics":m})
        # A deliberately high canary exposure is evaluated against the error budget.
        run("-m","canary.rollout","50")
        from canary.controller import evaluate
        decision=evaluate("http://127.0.0.1:8000/",500,5.0)
        final=json.loads((ROOT/"traffic.json").read_text())
        result={
          "stages":stages,
          "rollback_evaluation":decision,
          "final_canary_weight_percent":round(final["canary_weight"]*100,2),
          "rollback_applied":final["canary_weight"]==0,
          "result":"PASS" if decision["decision"]=="ROLLBACK" and final["canary_weight"]==0 else "FAIL"
        }
        (ROOT/"evidence"/"demo_results.json").write_text(json.dumps(result,indent=2))
        print(json.dumps(result,indent=2))
        if result["result"]!="PASS": raise SystemExit(1)
    finally:
        for p,l in procs:p.terminate()
        for p,l in procs:
            try:p.wait(timeout=3)
            except subprocess.TimeoutExpired:p.kill()
            l.close()
if __name__=="__main__":main()
