import json
import threading
import unittest
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from http.server import HTTPServer
from src.inventory import Handler, INVENTORY

class InventoryIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = INVENTORY.copy()
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.port}"
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(timeout=2)
        INVENTORY.clear(); INVENTORY.update(cls.original)
    def test_health_endpoint(self):
        with urlopen(self.base + "/health") as r:
            self.assertEqual(r.status, 200)
            self.assertEqual(json.loads(r.read()), {"status":"ok"})
    def test_get_stock_endpoint(self):
        with urlopen(self.base + "/stock/router") as r:
            self.assertEqual(r.status, 200)
            self.assertEqual(json.loads(r.read())["quantity"], 5)
    def test_post_then_get_stock(self):
        data=json.dumps({"item":"cable","quantity":4}).encode()
        req=Request(self.base+"/stock",data=data,headers={"Content-Type":"application/json"},method="POST")
        with urlopen(req) as r:
            self.assertEqual(r.status,201)
            self.assertEqual(json.loads(r.read())["quantity"],4)
        with urlopen(self.base+"/stock/cable") as r:
            self.assertEqual(json.loads(r.read())["quantity"],4)
    def test_unknown_item_returns_404(self):
        with self.assertRaises(HTTPError) as ctx: urlopen(self.base+"/stock/no-such-item")
        self.assertEqual(ctx.exception.code,404)

if __name__ == "__main__": unittest.main()
