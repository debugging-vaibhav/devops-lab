"""Tiny inventory service used to demonstrate CI/CD test gates."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

INVENTORY = {"router": 5, "switch": 3}

def get_stock(item: str) -> int:
    if not isinstance(item, str) or not item.strip():
        raise ValueError("item is required")
    key = item.strip().lower()
    if key not in INVENTORY:
        raise KeyError("item not found")
    return INVENTORY[key]

def add_stock(item: str, quantity: int) -> int:
    if not isinstance(item, str) or not item.strip():
        raise ValueError("item is required")
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        raise ValueError("quantity must be a positive integer")
    key = item.strip().lower()
    INVENTORY[key] = INVENTORY.get(key, 0) + quantity
    return INVENTORY[key]

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/stock/"):
            item = parsed.path.split("/", 2)[2]
            try:
                result = {"item": item, "quantity": get_stock(item)}
                self.send_response(200)
            except KeyError:
                result = {"error": "item not found"}
                self.send_response(404)
            except ValueError as exc:
                result = {"error": str(exc)}
                self.send_response(400)
        elif parsed.path == "/health":
            result = {"status": "ok"}
            self.send_response(200)
        else:
            result = {"error": "not found"}
            self.send_response(404)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())

    def do_POST(self):
        if urlparse(self.path).path != "/stock":
            self.send_response(404); self.end_headers(); return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 4096:
                raise ValueError("invalid request size")
            payload = json.loads(self.rfile.read(length))
            quantity = add_stock(payload.get("item"), payload.get("quantity"))
            body = {"item": payload["item"].strip().lower(), "quantity": quantity}
            self.send_response(201)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as exc:
            body = {"error": str(exc)}
            self.send_response(400)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

def run(host="127.0.0.1", port=8080):
    server = HTTPServer((host, port), Handler)
    print(f"Inventory service listening on http://{host}:{port}")
    server.serve_forever()

if __name__ == "__main__":
    run()
