"""Traffic router: sends a configured percentage to the canary backend."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError, URLError
from pathlib import Path
import argparse, json, random

class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            cfg=json.loads(Path(self.server.config).read_text())
            use_canary=random.random() < cfg["canary_weight"]
            target=cfg["canary"] if use_canary else cfg["stable"]
            with urlopen(target+self.path,timeout=2) as r:
                body=r.read(); status=r.status
        except HTTPError as e:
            body=e.read(); status=e.code
        except Exception:
            body=b'{"status":"proxy_error"}'; status=502
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def log_message(self,fmt,*args): pass

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--port",type=int,default=8000)
    p.add_argument("--config",default="traffic.json")
    a=p.parse_args()
    s=ThreadingHTTPServer(("127.0.0.1",a.port),ProxyHandler)
    s.config=a.config
    print(f"traffic router listening on {a.port}",flush=True)
    s.serve_forever()
if __name__=="__main__": main()
