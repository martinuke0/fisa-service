import unittest
from fisa_service.core import run

class Tests(unittest.TestCase):
    def test_offline(self):
        config = {"low_ratio": 0.7, "high_ratio": 1.35, "quiet_kwh": 20, "offline_kwh": 40, "months": [{"id": "iul", "share": 0.13}]}
        result = run({"kwp": 5, "specific_yield": 1000, "month": 1, "actual_kwh": 0, "online": False}, config)
        self.assertEqual(result["band"], "nu")

if __name__ == '__main__':
    unittest.main()
