"""Versioned demo application; canary can be configured to inject controlled failures."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse, json, random, time

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/health"):
            self.send_error(404); return
        if self.server.fail_rate and random.random() < self.server.fail_rate:
            body=json.dumps({"version":self.server.version,"status":"error"}).encode()
            self.send_response(500)
        else:
            body=json.dumps({"version":self.server.version,"status":"ok"}).encode()
            self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def log_message(self, fmt, *args): pass

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--version",required=True)
    p.add_argument("--port",type=int,required=True)
    p.add_argument("--fail-rate",type=float,default=0.0)
    a=p.parse_args()
    s=ThreadingHTTPServer(("127.0.0.1",a.port),Handler)
    s.version=a.version; s.fail_rate=a.fail_rate
    print(f"{a.version} listening on {a.port}, fail_rate={a.fail_rate}",flush=True)
    s.serve_forever()
if __name__=="__main__": main()
