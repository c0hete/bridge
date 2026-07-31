import json
import unittest
from pathlib import Path

from scripts.validate_open_flow import validate


ROOT = Path(__file__).parent


class OpenFlowValidationTests(unittest.TestCase):
    def load_fixture(self):
        path = ROOT / "fixtures" / "open-flow-v0.valid.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def test_valid_fixture(self):
        self.assertEqual(validate(self.load_fixture()), [])

    def test_mismatched_semaphore_is_rejected(self):
        snapshot = self.load_fixture()
        snapshot["semaphore"] = "red"
        self.assertIn("semaphore does not match status INTEGRATED", validate(snapshot))


if __name__ == "__main__":
    unittest.main()
