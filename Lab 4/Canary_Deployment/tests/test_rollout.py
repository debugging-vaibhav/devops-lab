import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import canary.rollout as rollout
from canary.controller import evaluate

class CanaryTests(unittest.TestCase):
    def test_weight_updates_config(self):
        with tempfile.TemporaryDirectory() as d:
            cfg=Path(d)/"traffic.json"
            cfg.write_text(json.dumps({"stable":"s","canary":"c","canary_weight":0}))
            with patch.object(rollout,"CONFIG",cfg):
                rollout.set_weight(10)
            self.assertEqual(json.loads(cfg.read_text())["canary_weight"],0.1)
    def test_invalid_weight_rejected(self):
        with self.assertRaises(ValueError): rollout.set_weight(101)
    def test_threshold_triggers_rollback(self):
        fake={"requests":100,"successes":90,"failures":10,"error_rate_percent":10.0,
              "average_latency_ms":2.0,"p95_latency_ms":4.0,"versions":{"canary-v2":10,"stable-v1":90}}
        with patch("canary.controller.sample",return_value=fake),patch("canary.controller.set_weight") as switch:
            result=evaluate("http://unused",100,5.0)
        self.assertEqual(result["decision"],"ROLLBACK")
        switch.assert_called_once_with(0)
    def test_below_threshold_continues(self):
        fake={"requests":100,"successes":99,"failures":1,"error_rate_percent":1.0,
              "average_latency_ms":2.0,"p95_latency_ms":4.0,"versions":{"canary-v2":10,"stable-v1":90}}
        with patch("canary.controller.sample",return_value=fake),patch("canary.controller.set_weight") as switch:
            result=evaluate("http://unused",100,5.0)
        self.assertEqual(result["decision"],"CONTINUE")
        switch.assert_not_called()
if __name__=="__main__":unittest.main()
