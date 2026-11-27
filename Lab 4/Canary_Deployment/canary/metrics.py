"""Send requests and calculate rollout metrics for the stable and canary versions."""
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
import json, time, statistics

def sample(url, count=200):
    statuses=[]; latencies=[]; versions={}
    for _ in range(count):
        start=time.perf_counter()
        try:
            with urlopen(url,timeout=2) as r:
                status=r.status; payload=json.loads(r.read())
        except HTTPError as e:
            status=e.code
            try: payload=json.loads(e.read())
            except Exception: payload={}
        except Exception:
            status=502; payload={}
        latencies.append((time.perf_counter()-start)*1000)
        statuses.append(status)
        version=payload.get("version","unknown")
        versions[version]=versions.get(version,0)+1
    failures=sum(1 for s in statuses if s>=500)
    return {
      "requests":count,
      "successes":count-failures,
      "failures":failures,
      "error_rate_percent":round(failures/count*100,2),
      "average_latency_ms":round(statistics.mean(latencies),2),
      "p95_latency_ms":round(sorted(latencies)[max(0,int(count*.95)-1)],2),
      "versions":versions
    }
