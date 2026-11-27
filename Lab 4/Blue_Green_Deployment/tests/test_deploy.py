import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import blue_green.deploy as deploy
from blue_green.proxy import active_upstream

CFG={"active":"blue","upstreams":{"blue":"http://b","green":"http://g"}}

class BlueGreenTests(unittest.TestCase):
    def test_switch_updates_active_environment(self):
        with tempfile.TemporaryDirectory() as d:
            cfg=Path(d)/"routing.json"; cfg.write_text(json.dumps(CFG))
            with patch.object(deploy,"CONFIG",cfg),patch.object(deploy,"ROOT",Path(d)):
                previous=deploy.switch("green",check_health=False)
            self.assertEqual(previous,"blue")
            self.assertEqual(json.loads(cfg.read_text())["active"],"green")
    def test_invalid_target_rejected(self):
        with self.assertRaises(ValueError): deploy.switch("red",check_health=False)
    def test_unhealthy_target_not_switched(self):
        with tempfile.TemporaryDirectory() as d:
            cfg=Path(d)/"routing.json"; cfg.write_text(json.dumps(CFG))
            with patch.object(deploy,"CONFIG",cfg),patch.object(deploy,"healthy",return_value=False):
                with self.assertRaises(RuntimeError): deploy.switch("green")
            self.assertEqual(json.loads(cfg.read_text())["active"],"blue")
    def test_proxy_reads_active_upstream(self):
        with tempfile.TemporaryDirectory() as d:
            cfg=Path(d)/"routing.json"
            cfg.write_text(json.dumps(CFG)); self.assertEqual(active_upstream(cfg),"http://b")
            cfg.write_text(json.dumps({**CFG,"active":"green"})); self.assertEqual(active_upstream(cfg),"http://g")
if __name__=="__main__":unittest.main()
