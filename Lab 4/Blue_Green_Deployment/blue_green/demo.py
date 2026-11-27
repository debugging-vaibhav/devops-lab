"""Demonstrate Blue-Green switching under concurrent traffic through one stable endpoint."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import subprocess, sys, time, json, threading
ROOT=Path(__file__).resolve().parent.parent
PY=sys.executable
PROXY="http://127.0.0.1:8000"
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
                if r.status==200: return
        except Exception: time.sleep(.06)
    raise RuntimeError("Service did not become ready: "+url)
def get(url):
    with urlopen(url,timeout=2) as r: return json.loads(r.read())
def main():
    try:
        start(["-m","blue_green.app","--environment","blue","--version","1.0","--port","8001"],"blue.log")
        start(["-m","blue_green.app","--environment","green","--version","2.0","--port","8002"],"green.log")
        ready("http://127.0.0.1:8001/health"); ready("http://127.0.0.1:8002/health")
        (ROOT/"routing.json").write_text(json.dumps({"active":"blue","upstreams":{
            "blue":"http://127.0.0.1:8001","green":"http://127.0.0.1:8002"}}))
        start(["-m","blue_green.proxy","--port","8000","--config","routing.json"],"proxy.log")
        ready(PROXY+"/health")
        initial=get(PROXY+"/")
        from blue_green.deploy import switch
        stop=threading.Event(); lock=threading.Lock()
        seen={}; stats={"requests":0,"failed":0}
        def client():
            # Each worker keeps sending requests while the switches happen.
            while not stop.is_set():
                try:
                    env=get(PROXY+"/")["environment"]
                    with lock: seen[env]=seen.get(env,0)+1; stats["requests"]+=1
                except Exception:
                    with lock: stats["failed"]+=1; stats["requests"]+=1
        workers=12
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for _ in range(workers): pool.submit(client)
            switches=[]
            for target in ["green","blue","green","blue","green"]:
                time.sleep(0.4)
                switches.append(f"{switch(target)} -> {target}")
            time.sleep(0.4); stop.set()
        final=get(PROXY+"/")
        result={
          "initial_response":initial,
          "concurrent_workers":workers,
          "switches":switches,
          "traffic_switches":len(switches),
          "requests_sent":stats["requests"],
          "failed_requests":stats["failed"],
          "responses_by_environment":seen,
          "final_response":final,
          "result":"PASS" if stats["failed"]==0 and set(seen)=={"blue","green"}
                   and final["environment"]=="green" else "FAIL"
        }
        (ROOT/"evidence"/"demo_results.json").write_text(json.dumps(result,indent=2))
        print(json.dumps(result,indent=2))
        if result["result"]!="PASS": raise SystemExit(1)
    finally:
        for p,l in procs: p.terminate()
        for p,l in procs:
            try: p.wait(timeout=3)
            except subprocess.TimeoutExpired: p.kill()
            l.close()
if __name__=="__main__": main()
