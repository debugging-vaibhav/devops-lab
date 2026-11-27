import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import gitops.controller as controller

class ReconcileTests(unittest.TestCase):
    def test_reconcile_applies_git_desired_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            manifest, cluster, audit = tmp/"desired.json", tmp/"cluster.json", tmp/"audit.log"
            desired = {"application":"demo","replicas":3,"image":"demo:1"}
            manifest.write_text(json.dumps(desired))
            with patch.object(controller, "MANIFEST", manifest), \
                 patch.object(controller, "CLUSTER", cluster), \
                 patch.object(controller, "AUDIT", audit), \
                 patch.object(controller, "git_revision", return_value="abc123"):
                self.assertTrue(controller.reconcile())
                self.assertEqual(json.loads(cluster.read_text()), desired)
                self.assertFalse(controller.reconcile())

    def test_reconcile_repairs_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            manifest, cluster, audit = tmp/"desired.json", tmp/"cluster.json", tmp/"audit.log"
            desired = {"replicas":3,"image":"demo:2"}
            manifest.write_text(json.dumps(desired))
            cluster.write_text(json.dumps({"replicas":1,"image":"manual"}))
            with patch.object(controller, "MANIFEST", manifest), \
                 patch.object(controller, "CLUSTER", cluster), \
                 patch.object(controller, "AUDIT", audit), \
                 patch.object(controller, "git_revision", return_value="abc123"):
                self.assertTrue(controller.reconcile())
                self.assertEqual(json.loads(cluster.read_text()), desired)

if __name__ == "__main__":
    unittest.main()
