"""Versioned demo application; the same code runs as the Blue and the Green environment."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse, json

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/health"):
            self.send_error(404); return
        body=json.dumps({"environment":self.server.environment,
                         "version":self.server.version,"status":"healthy"}).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers(); self.wfile.write(body)
    def log_message(self, fmt, *args): pass

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--environment",required=True,choices=["blue","green"])
    p.add_argument("--version",required=True)
    p.add_argument("--port",type=int,required=True)
    a=p.parse_args()
    s=ThreadingHTTPServer(("127.0.0.1",a.port),Handler)
    s.environment=a.environment; s.version=a.version
    print(f"{a.environment} v{a.version} listening on {a.port}",flush=True)
    s.serve_forever()
if __name__=="__main__": main()
