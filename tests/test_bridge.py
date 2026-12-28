import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "collaib" / "scripts"))
import collaib as bridge


class TestBridge(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "session with spaces"
        self.board = bridge.spec(ROOT / "examples" / "boards" / "homepage.json")
        bridge.create(self.root, [self.board])
        self.payload = {
            "id": "homepage", "round": 1, "action": "iterate", "base": 0, "picks": [0, 2, 1],
            "comments": {"2.1": "Try cooler colours", "1.all": "Keep this approach"},
            "note": "Keep the words", "selections": ["forged"]
        }

    def read(self, *args):
        return json.loads(subprocess.check_output(
            [sys.executable, bridge.__file__, "read", self.root, *args], text=True))

    def test_history(self):
        self.assertEqual(self.read()["status"], "waiting")
        with self.assertRaises(ValueError):
            bridge.publish(self.root, self.board, 1)
        first = bridge.submit(self.root, self.payload)
        self.assertEqual(first["selections"][1]["option"], "Playful")
        self.assertEqual(first["comments"][0]["part"], "Artwork")
        self.assertEqual(self.read(), first)
        with self.assertRaises(FileExistsError):
            bridge.submit(self.root, self.payload)
        bridge.publish(self.root, self.board, 1)
        with self.assertRaises(ValueError):
            bridge.submit(self.root, self.payload)
        second = bridge.submit(self.root, dict(self.payload, round=2, action="choose"))
        self.assertEqual(self.read(), dict(second, prior=[first]))
        self.assertEqual(self.read("--round", "1"), first)
        with self.assertRaises(ValueError):
            bridge.publish(self.root, self.board, 2)

    def test_reject(self):
        for edit in [{"base": True}, {"picks": [0,2,-1]}, {"id":"../state"}, {"comments":{"1.9":"?"}},
                     {"action":"choose","picks":[0,None,1]}, {"note":"x"*4001},
                     {"action":"other"}, {"picks":[None]*3,"comments":{},"note":""}]:
            with self.subTest(edit=str(edit)[:40]), self.assertRaises(ValueError):
                bridge.submit(self.root, dict(self.payload, **edit))
        self.assertEqual(self.read()["status"],"waiting")

    def test_comments_only(self):
        answer = bridge.submit(self.root, dict(self.payload, picks=[None]*3, base=None))
        self.assertEqual(answer["open"], self.board["parts"])

    def test_schema(self):
        bad = self.root / "test.json"
        for edit in [{"id":"../test"},{"options":[{}]}, {"parts":["Copy","Copy"]},
                     {"width":0}, {"parts":["one"]}]:
            bad.write_text(json.dumps(dict(self.board, **edit)))
            with self.assertRaises(ValueError):
                bridge.spec(bad)


if __name__ == "__main__":
    unittest.main()

