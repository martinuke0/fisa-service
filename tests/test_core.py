import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from fisa_service.cli import main
from fisa_service.core import run


ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def test_offline(self):
        config = {"low_ratio": 0.7, "high_ratio": 1.35, "quiet_kwh": 20, "offline_kwh": 40, "months": [{"id": "iul", "share": 0.13}]}
        result = run({"kwp": 5, "specific_yield": 1000, "month": 1, "actual_kwh": 0, "online": False}, config)
        self.assertEqual(result["band"], "nu")

    def test_sample_output(self):
        payload = json.loads((ROOT / "examples" / "sample.json").read_text(encoding="utf-8"))
        config = json.loads((ROOT / "config" / "default.json").read_text(encoding="utf-8"))
        saved = json.loads((ROOT / "examples" / "sample.out.json").read_text(encoding="utf-8"))
        self.assertEqual(run(payload, config), saved)
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([str(ROOT / "examples" / "sample.json")])
        self.assertEqual(code, 0)
        self.assertEqual(err.getvalue(), "")
        self.assertEqual(json.loads(out.getvalue()), saved)

    def test_bad_input(self):
        cases = [
            "{nu e json",
            "{}",
            json.dumps(
                {
                    "kwp": 5,
                    "specific_yield": 1000,
                    "month": 13,
                    "actual_kwh": 0,
                    "online": True,
                }
            ),
            json.dumps(
                {
                    "kwp": "5",
                    "specific_yield": 1000,
                    "month": 6,
                    "actual_kwh": 0,
                    "online": "yes",
                }
            ),
        ]
        for raw in cases:
            with self.subTest(raw=raw):
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / "bad.json"
                    path.write_text(raw, encoding="utf-8")
                    out = io.StringIO()
                    err = io.StringIO()
                    with redirect_stdout(out), redirect_stderr(err):
                        code = main([str(path)])
                self.assertEqual(code, 2)
                self.assertEqual(out.getvalue(), "")
                self.assertNotIn("Traceback", err.getvalue())
                payload = json.loads(err.getvalue())
                self.assertIn("error", payload)
                self.assertIsInstance(payload["error"], str)
                self.assertTrue(payload["error"])


if __name__ == "__main__":
    unittest.main()
