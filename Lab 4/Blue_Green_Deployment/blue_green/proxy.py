"""Stable client-facing proxy: forwards every request to the environment named in routing.json."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
from pathlib import Path
import argparse, json

def active_upstream(config_path):
    # Routing is re-read on every request, so a switch needs no proxy restart.
    cfg=json.loads(Path(config_path).read_text())
    return cfg["upstreams"][cfg["active"]]

class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            with urlopen(active_upstream(self.server.config)+self.path,timeout=2) as r:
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
    p.add_argument("--config",default="routing.json")
    a=p.parse_args()
    s=ThreadingHTTPServer(("127.0.0.1",a.port),ProxyHandler)
    s.config=a.config
    print(f"stable proxy listening on {a.port}",flush=True)
    s.serve_forever()
if __name__=="__main__": main()
